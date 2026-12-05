#include <cstdio>
int gcd(int a,int b){ while(b){ int t=a%b; a=b; b=t; } return a; }
int main(){ int n=0; if(scanf("%d",&n)!=1) return 1; long long s=0;
    for(int j=1;j<=n;j++) s+=gcd(j,n); printf("%lld\n",s); return 0; }
