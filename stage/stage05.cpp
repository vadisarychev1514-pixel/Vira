#include <cstdio>
#include <string>
int main(){ int n=0; if(scanf("%d",&n)!=1) return 1; std::string s;
    for(int j=0;j<n;j++) s+="ab"; printf("%zu\n",s.size()); return 0; }
