#include <cstdio>
#include <thread>
#include <mutex>
long long g=0; std::mutex m;
void w(){ for(int j=0;j<100000;j++){ std::lock_guard<std::mutex> lk(m); g++; } }
int main(){ int n=0; if(scanf("%d",&n)!=1) return 1; std::thread t1(w), t2(w);
    t1.join(); t2.join(); printf("%lld\n",g); return 0; }
