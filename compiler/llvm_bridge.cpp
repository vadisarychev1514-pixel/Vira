#include <llvm-c/Core.h>
#include <llvm-c/IRReader.h>
#include <llvm-c/Target.h>
#include <llvm-c/TargetMachine.h>
#include <llvm-c/Transforms/PassBuilder.h>
#include <lld/Common/Driver.h>

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <dirent.h>
#include <unistd.h>
#include <mutex>
#include <string>
#include <sys/stat.h>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>

LLD_HAS_DRIVER(elf)

namespace {

std::once_flag g_init_flag;

void init_llvm_once() {
  std::call_once(g_init_flag, []() {
    LLVMInitializeX86TargetInfo();
    LLVMInitializeX86Target();
    LLVMInitializeX86TargetMC();
    LLVMInitializeX86AsmPrinter();
    LLVMInitializeX86AsmParser();

    LLVMInitializeAArch64TargetInfo();
    LLVMInitializeAArch64Target();
    LLVMInitializeAArch64TargetMC();
    LLVMInitializeAArch64AsmPrinter();
    LLVMInitializeAArch64AsmParser();
  });
}

bool file_exists(const std::string &p) {
  struct stat st;
  return stat(p.c_str(), &st) == 0 && S_ISREG(st.st_mode);
}

bool dir_exists(const std::string &p) {
  struct stat st;
  return stat(p.c_str(), &st) == 0 && S_ISDIR(st.st_mode);
}

std::string find_first_file(const std::vector<std::string> &candidates) {
  for (const auto &c : candidates) {
    if (file_exists(c)) return c;
  }
  return "";
}

std::string find_gcc_lib_dir(bool is_aarch64) {
  const char *arch_dirs[] = {
      is_aarch64 ? "/usr/lib/gcc/aarch64-redhat-linux" : "/usr/lib/gcc/x86_64-redhat-linux",
      is_aarch64 ? "/usr/lib/gcc/aarch64-linux-gnu" : "/usr/lib/gcc/x86_64-linux-gnu",
      is_aarch64 ? "/usr/lib64/gcc/aarch64-linux-gnu" : "/usr/lib64/gcc/x86_64-linux-gnu",
  };
  for (const char *base : arch_dirs) {
    DIR *d = opendir(base);
    if (!d) continue;
    std::string best;
    struct dirent *ent;
    while ((ent = readdir(d)) != nullptr) {
      if (ent->d_name[0] == '.') continue;
      std::string cand = std::string(base) + "/" + ent->d_name;
      if (file_exists(cand + "/crtbegin.o")) {
        best = cand;
      }
    }
    closedir(d);
    if (!best.empty()) return best;
  }
  return "";
}

bool link_elf(const std::string &obj_path, const std::string &out_path,
              const std::string &triple, const char *extra_libs) {
  bool is_aarch64 = (triple.rfind("aarch64", 0) == 0 || triple.rfind("arm64", 0) == 0);
  static std::string cached_triple;
  static std::string cached_gcc;
  static std::string cached_crt1, cached_crti, cached_crtbegin, cached_crtend, cached_crtn;
  static std::vector<std::string> cached_ldirs;
  if (cached_triple != triple) {
    cached_triple = triple;
    cached_gcc = find_gcc_lib_dir(is_aarch64);
    cached_ldirs.clear();
    if (!cached_gcc.empty() && dir_exists(cached_gcc)) cached_ldirs.push_back(cached_gcc);
    std::vector<std::string> cands_dir;
    if (is_aarch64) {
      cands_dir = {"/usr/aarch64-linux-gnu/lib", "/usr/lib/aarch64-linux-gnu", "/usr/lib", "/lib"};
    } else {
      cands_dir = {"/usr/lib64", "/lib64", "/usr/lib/x86_64-linux-gnu", "/usr/lib", "/lib"};
    }
    for (const auto &d : cands_dir) {
      if (dir_exists(d)) cached_ldirs.push_back(d);
    }
    auto find_crt = [&](const char *name) -> std::string {
      std::vector<std::string> cands;
      for (const auto &d : cached_ldirs) cands.push_back(d + "/" + name);
      return find_first_file(cands);
    };
    cached_crt1 = find_crt("crt1.o");
    cached_crti = find_crt("crti.o");
    cached_crtbegin = find_crt("crtbegin.o");
    cached_crtend = find_crt("crtend.o");
    cached_crtn = find_crt("crtn.o");
  }
  const std::string &gcc_dir = cached_gcc;
  const std::string &crt1 = cached_crt1;
  const std::string &crti = cached_crti;
  const std::string &crtbegin = cached_crtbegin;
  const std::string &crtend = cached_crtend;
  const std::string &crtn = cached_crtn;

  std::vector<std::string> owned;
  auto add = [&](const std::string &s) { owned.push_back(s); };

  add("ld.lld");
  add("--hash-style=gnu");
  add("--eh-frame-hdr");
  add("-m");
  add(is_aarch64 ? "aarch64linux" : "elf_x86_64");
  add("-dynamic-linker");
  add(is_aarch64 ? "/lib/ld-linux-aarch64.so.1" : "/lib64/ld-linux-x86-64.so.2");
  add("-o");
  add(out_path);

  if (!crt1.empty()) add(crt1);
  if (!crti.empty()) add(crti);
  if (!crtbegin.empty()) add(crtbegin);

  for (const auto &d : cached_ldirs) {
    add("-L" + d);
  }

  add(obj_path);

  if (extra_libs && extra_libs[0]) {
    std::string cur;
    for (const char *p = extra_libs; *p; ++p) {
      if (*p == ' ' || *p == '\t' || *p == '\n') {
        if (!cur.empty()) {
          add(cur);
          cur.clear();
        }
      } else {
        cur.push_back(*p);
      }
    }
    if (!cur.empty()) add(cur);
  }

  add("-lm");
  add("-lc");
  if (!gcc_dir.empty()) {
    add("-lgcc");
    add("--as-needed");
    add("-lgcc_s");
    add("--no-as-needed");
  }

  if (!crtend.empty()) add(crtend);
  if (!crtn.empty()) add(crtn);

  std::vector<const char *> args;
  args.reserve(owned.size());
  for (const auto &s : owned) args.push_back(s.c_str());

  return lld::elf::link(args, llvm::outs(), llvm::errs(), false, false);
}

// --- TBAA annotation for %__DynArr -----------------------------------------
// The compiler emits header accesses (data/len/cap/flag fields) and element
// accesses through the data pointer as plain loads/stores. Without TBAA the
// alias analysis must assume an element store may clobber the header, so
// LICM cannot hoist the data-pointer load out of hot loops (qsort, binary
// search, pointer chasing). Tagging header fields and elements with disjoint
// TBAA nodes (siblings under one parent) lets AA prove them disjoint, which
// is sound: the header is its own malloc block and the buffer is a separate
// malloc/realloc block, never overlapping. Textual pass over the IR before
// parsing; SSA tracking resets at each function definition.
bool parse_lhs_var(const std::string &line, std::string &out) {
  std::size_t pct = line.find('%');
  if (pct == std::string::npos || pct + 1 >= line.size()) return false;
  if (line[pct + 1] == '"') return false;
  std::size_t eq = line.find(" = ", pct);
  if (eq == std::string::npos) return false;
  out = line.substr(pct + 1, eq - (pct + 1));
  return !out.empty();
}

bool last_ptr_var(const std::string &line, std::string &out) {
  std::size_t pos = std::string::npos;
  for (std::size_t p = line.find("ptr %"); p != std::string::npos;
       p = line.find("ptr %", p + 4))
    pos = p;
  if (pos == std::string::npos) return false;
  std::size_t b = pos + 5;
  if (b >= line.size() || line[b] == '"') return false;
  std::size_t e = b;
  while (e < line.size() &&
         (std::isalnum((unsigned char)line[e]) || line[e] == '_' ||
          line[e] == '.' || line[e] == '-' || line[e] == '$'))
    ++e;
  if (e == b) return false;
  out = line.substr(b, e - b);
  return true;
}

bool last_ptr_global(const std::string &line, std::string &out) {
  std::size_t pos = std::string::npos;
  for (std::size_t p = line.find("ptr "); p != std::string::npos;
       p = line.find("ptr ", p + 4))
    pos = p;
  if (pos == std::string::npos) return false;
  std::size_t b = pos + 4;
  if (b >= line.size() || line[b] != '@') return false;
  ++b;
  if (b < line.size() && line[b] == '"') return false;
  std::size_t e = b;
  while (e < line.size() &&
         (std::isalnum((unsigned char)line[e]) || line[e] == '_' ||
          line[e] == '.' || line[e] == '-' || line[e] == '$'))
    ++e;
  if (e == b) return false;
  out = line.substr(b, e - b);
  return true;
}

int dynarr_field_index(const std::string &line) {
  std::size_t p = line.find("%__DynArr,");
  if (p == std::string::npos) return -1;
  const std::string needle = ", i32 0, i32 ";
  std::size_t q = line.find(needle, p);
  if (q == std::string::npos) return -1;
  std::size_t b = q + needle.size();
  if (b >= line.size() || !std::isdigit((unsigned char)line[b])) return -1;
  return line[b] - '0';
}

int tbaa_size_for_type(const std::string &ty) {
  if (ty == "i8") return 1;
  if (ty == "i16") return 2;
  if (ty == "i32" || ty == "float") return 4;
  if (ty == "i128") return 16;
  return 8; // i64, double, ptr and anything else: widest common access
}

std::string annotate_dynarr_tbaa(const std::string &ir) {
  // Find the largest existing numeric metadata id to avoid collisions.
  int max_id = 0;
  for (std::size_t i = 0; i + 1 < ir.size(); ++i) {
    if (ir[i] != '!' || (i > 0 && ir[i - 1] != '\n')) continue;
    std::size_t j = i + 1;
    if (j >= ir.size() || !std::isdigit((unsigned char)ir[j])) continue;
    int v = 0;
    while (j < ir.size() && std::isdigit((unsigned char)ir[j])) {
      v = v * 10 + (ir[j] - '0');
      ++j;
    }
    if (j + 2 < ir.size() && ir[j] == ' ' && ir[j + 1] == '=' && ir[j + 2] == ' ')
      if (v > max_id) max_id = v;
  }
  const int tu = max_id + 1;
  const int dty = max_id + 2;
  const int fld[4] = {max_id + 3, max_id + 4, max_id + 5, max_id + 6};
  const int elem = max_id + 7;
  const int acc_fld[4] = {max_id + 8, max_id + 9, max_id + 10, max_id + 11};
  const int acc_elem[5] = {max_id + 12, max_id + 13, max_id + 14, max_id + 15,
                           max_id + 16};
  const int sizes[5] = {1, 2, 4, 8, 16};
  auto elem_acc = [&](int sz) {
    for (int k = 0; k < 5; ++k)
      if (sizes[k] == sz) return acc_elem[k];
    return acc_elem[3];
  };

  // Scalar globals get one TBAA type node per global (siblings under the
  // tu root), so direct loads/stores through a named global are proven
  // disjoint from dynarr element/header accesses and from other globals.
  // Sound: distinct globals never overlap, and dynarr buffers are separate
  // allocations that never point into a named scalar global. Only exact
  // `ptr @name` operands are tagged; gep/cast accesses stay untagged.
  std::unordered_set<std::string> scalar_globals;
  {
    std::size_t p0 = 0;
    while (p0 < ir.size()) {
      std::size_t nl2 = ir.find('\n', p0);
      std::string gl = (nl2 == std::string::npos)
                           ? ir.substr(p0)
                           : ir.substr(p0, nl2 - p0);
      p0 = (nl2 == std::string::npos) ? ir.size() : nl2 + 1;
      if (gl.empty() || gl[0] != '@') continue;
      std::size_t eq = gl.find(" = ");
      std::size_t gp = gl.find(" global ");
      if (eq == std::string::npos || gp == std::string::npos || gp < eq)
        continue;
      std::string gname = gl.substr(1, eq - 1);
      std::size_t tb = gp + 8;
      std::size_t te = gl.find_first_of(" ,", tb);
      if (te == std::string::npos) continue;
      std::string gty = gl.substr(tb, te - tb);
      if (!gty.empty() && gty[0] != '[') scalar_globals.insert(gname);
    }
  }
  std::unordered_map<std::string, int> glob_ty_id;
  std::unordered_map<std::string, int> glob_acc_id;
  std::vector<std::string> glob_defs;
  int next_meta_id = max_id + 17;
  auto access_type = [](const std::string &line, const std::string &trimmed,
                        bool is_load) -> std::string {
    if (is_load) {
      std::size_t lp = line.find("= load ");
      if (lp == std::string::npos) return "";
      std::size_t tb = lp + 7;
      std::size_t te = line.find_first_of(" ,", tb);
      return line.substr(tb, te - tb);
    }
    std::size_t tb = 6;
    while (tb < trimmed.size() && trimmed[tb] == ' ') ++tb;
    std::size_t te = trimmed.find_first_of(" ,", tb);
    return trimmed.substr(tb, te - tb);
  };

  std::unordered_map<std::string, int> field_of;
  std::unordered_set<std::string> data_var;
  std::unordered_set<std::string> elem_var;

  std::string out;
  out.reserve(ir.size() + 4096);
  std::size_t i = 0;
  bool any_tagged = false;
  while (i < ir.size()) {
    std::size_t nl = ir.find('\n', i);
    std::string line = (nl == std::string::npos)
                           ? ir.substr(i)
                           : ir.substr(i, nl - i);
    const bool has_nl = (nl != std::string::npos);
    i = has_nl ? nl + 1 : ir.size();

    if (line.rfind("define ", 0) == 0) {
      field_of.clear();
      data_var.clear();
      elem_var.clear();
    }

    std::string lhs, pvar;
    bool is_load = line.find("= load ") != std::string::npos;
    std::string trimmed = line;
    std::size_t tsp = trimmed.find_first_not_of(" \t");
    if (tsp != std::string::npos) trimmed = trimmed.substr(tsp);
    bool is_store = trimmed.rfind("store ", 0) == 0;

    int tag = -1;
    bool has_pvar = last_ptr_var(line, pvar);
    std::string gname;
    bool has_glob = last_ptr_global(line, gname);
    if ((is_load || is_store) && line.find("!tbaa") == std::string::npos &&
        has_pvar) {
      auto fit = field_of.find(pvar);
      if (fit != field_of.end()) {
        // Only field 0 (data ptr) is tagged by default: tagging len/cap
        // changed codegen heuristics in push loops for the worse
        // (measured on 11_list). VIRA_TBAA_FULL_FIELDS enables all fields.
        static const bool full_fields =
            std::getenv("VIRA_TBAA_FULL_FIELDS") != nullptr;
        if (fit->second == 0 || full_fields) tag = acc_fld[fit->second];
      } else if (elem_var.count(pvar)) {
        std::string ty;
        if (is_load) {
          std::size_t lp = line.find("= load ");
          std::size_t tb = lp + 7;
          std::size_t te = line.find_first_of(" ,", tb);
          ty = line.substr(tb, te - tb);
        } else {
          std::size_t tb = 6;
          while (tb < trimmed.size() && trimmed[tb] == ' ') ++tb;
          std::size_t te = trimmed.find_first_of(" ,", tb);
          ty = trimmed.substr(tb, te - tb);
        }
        tag = elem_acc(tbaa_size_for_type(ty));
      }
    }
    if (tag < 0 && (is_load || is_store) &&
        line.find("!tbaa") == std::string::npos && !has_pvar && has_glob &&
        scalar_globals.count(gname)) {
      int sz = tbaa_size_for_type(access_type(line, trimmed, is_load));
      int tyid;
      auto tit = glob_ty_id.find(gname);
      if (tit == glob_ty_id.end()) {
        tyid = next_meta_id++;
        glob_ty_id[gname] = tyid;
        std::string safe;
        for (char c : gname) {
          if (std::isalnum((unsigned char)c) || c == '_' || c == '.' ||
              c == '-' || c == '$')
            safe += c;
          else
            safe += '_';
        }
        char dbuf[512];
        std::snprintf(dbuf, sizeof(dbuf), "!%d = !{!\"vira.global.%s\", !%d, i64 0}\n",
                      tyid, safe.c_str(), tu);
        glob_defs.push_back(dbuf);
      } else {
        tyid = tit->second;
      }
      std::string key = gname + "|" + std::to_string(sz);
      auto ait = glob_acc_id.find(key);
      if (ait == glob_acc_id.end()) {
        int aid = next_meta_id++;
        glob_acc_id[key] = aid;
        char dbuf[256];
        std::snprintf(dbuf, sizeof(dbuf), "!%d = !{!%d, !%d, i64 %d}\n", aid,
                      tyid, tyid, sz);
        glob_defs.push_back(dbuf);
        tag = aid;
      } else {
        tag = ait->second;
      }
    }
    if (tag >= 0) {
      line += ", !tbaa !" + std::to_string(tag);
      any_tagged = true;
    }

    // Update SSA tracking from this line's definition.
    if (parse_lhs_var(line, lhs)) {
      if (line.find("getelementptr") != std::string::npos) {
        int f = dynarr_field_index(line);
        if (f >= 0 && f < 4) {
          field_of[lhs] = f;
        } else if (last_ptr_var(line, pvar) && data_var.count(pvar)) {
          elem_var.insert(lhs);
        }
      } else if (is_load && last_ptr_var(line, pvar)) {
        auto fit = field_of.find(pvar);
        if (fit != field_of.end() && fit->second == 0)
          data_var.insert(lhs);
      }
    }

    out += line;
    if (has_nl) out += '\n';
  }
  if (!any_tagged) return ir;

  if (out.empty() || out.back() != '\n') out += '\n';
  char buf[1024];
  std::snprintf(buf, sizeof(buf),
                "!%d = !{!\"vira.tu\"}\n"
                "!%d = !{!\"vira.dynarr\", !%d, i64 0}\n"
                "!%d = !{!\"data\", !%d, i64 0}\n"
                "!%d = !{!\"len\", !%d, i64 8}\n"
                "!%d = !{!\"cap\", !%d, i64 16}\n"
                "!%d = !{!\"flag\", !%d, i64 24}\n"
                "!%d = !{!\"elem\", !%d, i64 32}\n"
                "!%d = !{!%d, !%d, i64 8}\n"
                "!%d = !{!%d, !%d, i64 8}\n"
                "!%d = !{!%d, !%d, i64 8}\n"
                "!%d = !{!%d, !%d, i64 8}\n"
                "!%d = !{!%d, !%d, i64 1}\n"
                "!%d = !{!%d, !%d, i64 2}\n"
                "!%d = !{!%d, !%d, i64 4}\n"
                "!%d = !{!%d, !%d, i64 8}\n"
                "!%d = !{!%d, !%d, i64 16}\n",
                tu, dty, tu, fld[0], dty, fld[1], dty, fld[2], dty, fld[3],
                dty, elem, dty, acc_fld[0], fld[0], fld[0], acc_fld[1], fld[1],
                fld[1], acc_fld[2], fld[2], fld[2], acc_fld[3], fld[3], fld[3],
                acc_elem[0], elem, elem, acc_elem[1], elem, elem, acc_elem[2],
                elem, elem, acc_elem[3], elem, elem, acc_elem[4], elem, elem);
  out += buf;
  for (auto &d : glob_defs) out += d;
  return out;
}

// Give malloc-family declarations precise memory effects. Without them the
// optimizer must assume a realloc/malloc/free call can read or write any
// memory (including named globals), which blocks scalar promotion of
// globals across grow-path calls in hot loops. Sound: these functions only
// access the allocation buffers they own (inaccessible memory). Textual
// pass over declarations; skipped if a memory() effect is already present.
std::string annotate_allocator_effects(const std::string &ir) {
  std::string out;
  out.reserve(ir.size() + 1024);
  std::size_t i = 0;
  while (i < ir.size()) {
    std::size_t nl = ir.find('\n', i);
    std::string line =
        (nl == std::string::npos) ? ir.substr(i) : ir.substr(i, nl - i);
    const bool has_nl = (nl != std::string::npos);
    i = has_nl ? nl + 1 : ir.size();
    if (line.rfind("declare ", 0) == 0 &&
        line.find("memory(") == std::string::npos) {
      const char *eff = nullptr;
      if (line.find(" @malloc(") != std::string::npos ||
          line.find(" @calloc(") != std::string::npos ||
          line.find(" @realloc(") != std::string::npos ||
          line.find(" @mmap(") != std::string::npos ||
          line.find(" @mremap(") != std::string::npos)
        eff = " memory(inaccessiblemem: readwrite)";
      else if (line.find(" @free(") != std::string::npos ||
               line.find(" @munmap(") != std::string::npos)
        eff = " memory(inaccessiblemem: write)";
      if (eff) {
        std::size_t ins = line.size();
        std::size_t rp = line.rfind(')');
        if (rp != std::string::npos) {
          std::size_t h = line.find(" #", rp);
          if (h != std::string::npos) ins = h;
        }
        line.insert(ins, eff);
      }
    }
    out += line;
    if (has_nl) out += '\n';
  }
  return out;
}

} // namespace

extern "C" int lang_compile_ir(const char *ir_text, const char *out_path,
                               const char *target_triple, int opt_level,
                               int emit_obj_only, const char *extra_libs) {
  if (!ir_text || !out_path) { std::fprintf(stderr, "VA409: internal bridge error: null input\n"); return 1; }
  init_llvm_once();

  std::string stage_storage = annotate_allocator_effects(ir_text);
  std::string annotated_storage;
  const char *ir_to_parse = stage_storage.c_str();
  std::size_t ir_len = stage_storage.size();
  if (!std::getenv("VIRA_NO_TBAA")) {
    annotated_storage = annotate_dynarr_tbaa(stage_storage);
    ir_to_parse = annotated_storage.c_str();
    ir_len = annotated_storage.size();
  }

  LLVMContextRef ctx = LLVMContextCreate();
  LLVMMemoryBufferRef buf =
      LLVMCreateMemoryBufferWithMemoryRange(ir_to_parse, ir_len, "lang_ir", 0);

  LLVMModuleRef mod = nullptr;
  char *err = nullptr;
  if (LLVMParseIRInContext(ctx, buf, &mod, &err) != 0) {
    std::fprintf(stderr, "VA404: LLVM IR parse error: %s\n", err ? err : "unknown");
    if (err) LLVMDisposeMessage(err);
    LLVMContextDispose(ctx);
    return 1;
  }

  std::string triple;
  if (target_triple && target_triple[0]) {
    triple = target_triple;
  } else {
    char *def_triple = LLVMGetDefaultTargetTriple();
    triple = def_triple ? def_triple : "x86_64-unknown-linux-gnu";
    if (def_triple) LLVMDisposeMessage(def_triple);
  }
  LLVMSetTarget(mod, triple.c_str());

  LLVMTargetRef target = nullptr;
  if (LLVMGetTargetFromTriple(triple.c_str(), &target, &err) != 0) {
    std::fprintf(stderr, "VA405: LLVM target error (%s): %s\n", triple.c_str(),
                 err ? err : "unknown");
    if (err) LLVMDisposeMessage(err);
    LLVMDisposeModule(mod);
    LLVMContextDispose(ctx);
    return 1;
  }

  LLVMCodeGenOptLevel cg_opt =
      opt_level > 0 ? LLVMCodeGenLevelAggressive : LLVMCodeGenLevelNone;
  const char *cpu_name = "generic";
  const char *cpu_feats = "";
  char *host_cpu = nullptr;
  char *host_feats = nullptr;
  if (opt_level >= 2 && (!target_triple || !target_triple[0])) {
    host_cpu = LLVMGetHostCPUName();
    host_feats = LLVMGetHostCPUFeatures();
    if (host_cpu && host_cpu[0]) cpu_name = host_cpu;
    if (host_feats) cpu_feats = host_feats;
  }
  LLVMTargetMachineRef tm = LLVMCreateTargetMachine(
      target, triple.c_str(), cpu_name, cpu_feats, cg_opt, LLVMRelocPIC, LLVMCodeModelDefault);
  if (std::getenv("VIRA_BRIDGE_DEBUG")) {
    std::fprintf(stderr, "[bridge] opt=%d triple=[%s] cpu=%s feats_len=%zu\n",
                 opt_level, target_triple ? target_triple : "(null)", cpu_name,
                 cpu_feats ? std::strlen(cpu_feats) : 0);
  }
  if (host_cpu) LLVMDisposeMessage(host_cpu);
  if (host_feats) LLVMDisposeMessage(host_feats);
  if (!tm) {
    std::fprintf(stderr, "VA406: LLVMCreateTargetMachine failed\n");
    LLVMDisposeModule(mod);
    LLVMContextDispose(ctx);
    return 1;
  }
  LLVMTargetDataRef dl = LLVMCreateTargetDataLayout(tm);
  char *dl_str = LLVMCopyStringRepOfTargetData(dl);
  std::string custom_dl = dl_str ? dl_str : "";
  LLVMDisposeMessage(dl_str);
  if (custom_dl.find("i24:") == std::string::npos) custom_dl += "-i24:8";
  if (custom_dl.find("i48:") == std::string::npos) custom_dl += "-i48:16";
  if (custom_dl.find("i96:") == std::string::npos) custom_dl += "-i96:32";
  LLVMSetDataLayout(mod, custom_dl.c_str());
  LLVMDisposeTargetData(dl);

  if (opt_level == 0) {
    LLVMPassBuilderOptionsRef pb_opts = LLVMCreatePassBuilderOptions();
    LLVMErrorRef pass_err = LLVMRunPasses(mod, "function(mem2reg)", tm, pb_opts);
    LLVMDisposePassBuilderOptions(pb_opts);
    if (pass_err) { LLVMDisposeErrorMessage(LLVMGetErrorMessage(pass_err)); }
  } else {
    LLVMPassBuilderOptionsRef pb_opts = LLVMCreatePassBuilderOptions();
    if (std::getenv("VIRA_NO_UNROLL"))
      LLVMPassBuilderOptionsSetLoopUnrolling(pb_opts, 0);
    if (std::getenv("VIRA_NO_LV"))
      LLVMPassBuilderOptionsSetLoopVectorization(pb_opts, 0);
    if (std::getenv("VIRA_NO_SLP"))
      LLVMPassBuilderOptionsSetSLPVectorization(pb_opts, 0);
    if (const char *it = std::getenv("VIRA_INLINER_THRESHOLD"))
      LLVMPassBuilderOptionsSetInlinerThreshold(pb_opts, std::atoi(it));
    const char *pipe_env = std::getenv("VIRA_PIPELINE");
    std::string pipeline = pipe_env ? pipe_env
                                    : (opt_level >= 2 ? "default<O3>" : "default<O2>");
    LLVMErrorRef pass_err = LLVMRunPasses(mod, pipeline.c_str(), tm, pb_opts);
    LLVMDisposePassBuilderOptions(pb_opts);
    if (pass_err) {
      char *msg = LLVMGetErrorMessage(pass_err);
      std::fprintf(stderr, "VA407: LLVM pass error: %s\n", msg ? msg : "unknown");
      if (msg) LLVMDisposeErrorMessage(msg);
      LLVMDisposeTargetMachine(tm);
      LLVMDisposeModule(mod);
      LLVMContextDispose(ctx);
      return 1;
    }
  }

  // PID-суффикс: у параллельных сборок не должно быть общего <out>.o —
  // иначе один процесс удаляет объектник до того, как другой слинкует
  // ("cannot open ... .bin.o").
  std::string obj_path = emit_obj_only ? std::string(out_path)
                                       : (std::string(out_path) + "." + std::to_string(getpid()) + ".o");
  if (LLVMTargetMachineEmitToFile(tm, mod, const_cast<char *>(obj_path.c_str()),
                                  LLVMObjectFile, &err) != 0) {
    std::fprintf(stderr, "VA408: LLVM emit error: %s\n", err ? err : "unknown");
    if (err) LLVMDisposeMessage(err);
    LLVMDisposeTargetMachine(tm);
    LLVMDisposeModule(mod);
    LLVMContextDispose(ctx);
    return 1;
  }

  LLVMDisposeTargetMachine(tm);
  LLVMDisposeModule(mod);
  LLVMContextDispose(ctx);

  if (emit_obj_only) return 0;

  // Линкуем во временное имя и переименовываем атомарно: параллельная
  // сборка не должна увидеть недописанный <out>.
  std::string tmp_out = std::string(out_path) + ".tmp." + std::to_string(getpid());
  bool ok = link_elf(obj_path, tmp_out, triple, extra_libs);
  if (ok && std::rename(tmp_out.c_str(), out_path) != 0) {
    std::fprintf(stderr, "VA408: rename %s -> %s failed\n", tmp_out.c_str(), out_path);
    ok = false;
  }
  if (!ok) {
    std::fprintf(stderr, "VA408: link failed\n");
    std::remove(tmp_out.c_str());
  }
  std::remove(obj_path.c_str());
  return ok ? 0 : 1;
}
