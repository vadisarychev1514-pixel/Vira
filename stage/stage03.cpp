#include <cstdio>
int main(){ long long n=0; if(scanf("%lld",&n)!=1) return 1; signed char a=1; short b=2; int c=3; long long d=4, s=0;
    for(long long j=0;j<n;j++){ a=(signed char)((a+1)%100); b=(short)((b+2)%1000); c=(c+3)%100000; d=(d+4)%1000000; s+=a+b+c+d; }
    printf("%lld\n",s); return 0; }
