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
#include <mutex>
#include <string>
#include <sys/stat.h>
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

} // namespace

extern "C" int lang_compile_ir(const char *ir_text, const char *out_path,
                               const char *target_triple, int opt_level,
                               int emit_obj_only, const char *extra_libs) {
  if (!ir_text || !out_path) return 1;
  init_llvm_once();

  LLVMContextRef ctx = LLVMContextCreate();
  LLVMMemoryBufferRef buf =
      LLVMCreateMemoryBufferWithMemoryRange(ir_text, std::strlen(ir_text), "lang_ir", 0);

  LLVMModuleRef mod = nullptr;
  char *err = nullptr;
  if (LLVMParseIRInContext(ctx, buf, &mod, &err) != 0) {
    std::fprintf(stderr, "LLVM IR parse error: %s\n", err ? err : "unknown");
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
    std::fprintf(stderr, "LLVM target error (%s): %s\n", triple.c_str(),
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
  if (host_cpu) LLVMDisposeMessage(host_cpu);
  if (host_feats) LLVMDisposeMessage(host_feats);
  if (!tm) {
    std::fprintf(stderr, "LLVMCreateTargetMachine failed\n");
    LLVMDisposeModule(mod);
    LLVMContextDispose(ctx);
    return 1;
  }

  LLVMTargetDataRef dl = LLVMCreateTargetDataLayout(tm);
  LLVMSetModuleDataLayout(mod, dl);
  LLVMDisposeTargetData(dl);

  if (opt_level == 0) {
    LLVMPassBuilderOptionsRef pb_opts = LLVMCreatePassBuilderOptions();
    LLVMErrorRef pass_err = LLVMRunPasses(mod, "function(mem2reg)", tm, pb_opts);
    LLVMDisposePassBuilderOptions(pb_opts);
    if (pass_err) { LLVMDisposeErrorMessage(LLVMGetErrorMessage(pass_err)); }
  } else {
    LLVMPassBuilderOptionsRef pb_opts = LLVMCreatePassBuilderOptions();
    std::string pipeline = (opt_level >= 2 ? "default<O3>" : "default<O2>");
    LLVMErrorRef pass_err = LLVMRunPasses(mod, pipeline.c_str(), tm, pb_opts);
    LLVMDisposePassBuilderOptions(pb_opts);
    if (pass_err) {
      char *msg = LLVMGetErrorMessage(pass_err);
      std::fprintf(stderr, "LLVM pass error: %s\n", msg ? msg : "unknown");
      if (msg) LLVMDisposeErrorMessage(msg);
      LLVMDisposeTargetMachine(tm);
      LLVMDisposeModule(mod);
      LLVMContextDispose(ctx);
      return 1;
    }
  }

  std::string obj_path = emit_obj_only ? std::string(out_path) : (std::string(out_path) + ".o");
  if (LLVMTargetMachineEmitToFile(tm, mod, const_cast<char *>(obj_path.c_str()),
                                  LLVMObjectFile, &err) != 0) {
    std::fprintf(stderr, "LLVM emit error: %s\n", err ? err : "unknown");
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

  bool ok = link_elf(obj_path, out_path, triple, extra_libs);
  std::remove(obj_path.c_str());
  return ok ? 0 : 1;
}
