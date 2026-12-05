#include <cstdio>
int inc_val(){ return 33; }
int main(){ int n=0; if(scanf("%d",&n)!=1) return 1; int s=0;
    for(int j=0;j<n;j++) s+=inc_val(); printf("%d\n",s); return 0; }
