#include <stdint.h>
int32_t Java_NativeCalc_twice(void *env, void *cls,int32_t n) {return n*2;}
int64_t Java_NativeCalc_add(void *env, void *cls,int64_t a,int64_t b) {return a+b;}
double Java_NativeCalc_half(void *env, void *cls,double n) {return n/2;}
int32_t Java_NativeCalc_version(void ***env,void *cls) {int32_t (*getversion)(void *)=(int32_t (*)(void *))(*env)[4]; return getversion(env);}
