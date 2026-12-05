#include <cstdio>
int main(){ int n=0; if(scanf("%d",&n)!=1) return 1; int k=n/1000; long long s=0;
    for(int a=0;a<k;a++) for(int b=0;b<1000;b++) s+=a*b; printf("%lld\n",s); return 0; }
