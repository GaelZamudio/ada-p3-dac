#include <algorithm>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
#ifdef _WIN32
#include <windows.h>
#include <psapi.h>
#else
#include <sys/resource.h>
#endif

using I = std::int64_t;
using Clock = std::chrono::steady_clock;
std::uint64_t mix(std::uint64_t x) {
    x += 0x9e3779b97f4a7c15ULL;
    x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
    x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL;
    return x ^ (x >> 31);
}
double peak_mib() {
#ifdef _WIN32
    PROCESS_MEMORY_COUNTERS info{};
    if (!GetProcessMemoryInfo(GetCurrentProcess(), &info, sizeof(info)))
        throw std::runtime_error("No se pudo medir memoria");
    return double(info.PeakWorkingSetSize) / 1048576;
#else
    rusage info{};
    getrusage(RUSAGE_SELF, &info);
#ifdef __APPLE__
    return double(info.ru_maxrss) / 1048576;
#else
    return double(info.ru_maxrss) / 1024;
#endif
#endif
}
template<class T> T quickselect(std::vector<T>& a, std::size_t k) {
    if (k < 1 || k > a.size()) throw std::invalid_argument("k fuera de rango");
    --k;
    // Intervalo semiabierto [lo, hi), particion de tres vias.
    std::size_t lo = 0, hi = a.size();
    while (hi - lo > 1) {
        T pivot = a[lo + (hi-lo)/2];
        std::size_t lt = lo, i = lo, gt = hi;
        while (i < gt) {
            if (a[i] < pivot) std::swap(a[lt++], a[i++]);
            else if (a[i] > pivot) std::swap(a[i], a[--gt]);
            else ++i;
        }
        if (k < lt) hi = lt;
        else if (k >= gt) lo = gt;
        else return a[k];
    }
    return a[lo];
}

// Dos representaciones reales: filas separadas o vector contiguo indexado i*n+j.
struct Matrix {
    int n;
    bool flat;
    std::vector<I> data;
    std::vector<std::vector<I>> rows;
    Matrix(int size, bool contiguous): n(size), flat(contiguous) {
        if (flat) data.resize(std::size_t(n)*n);
        else rows.assign(n, std::vector<I>(n));
    }
    I& at(int i, int j) { return flat ? data[std::size_t(i)*n+j] : rows[i][j]; }
    I at(int i, int j) const { return flat ? data[std::size_t(i)*n+j] : rows[i][j]; }
};
Matrix add(const Matrix& a, const Matrix& b, int sign=1) {
    Matrix c(a.n, a.flat);
    for (int i=0; i<a.n; ++i) for (int j=0; j<a.n; ++j)
        c.at(i,j) = a.at(i,j) + sign*b.at(i,j);
    return c;
}
Matrix block(const Matrix& a, int row, int col) {
    Matrix c(a.n/2, a.flat);
    for (int i=0; i<c.n; ++i) for (int j=0; j<c.n; ++j)
        c.at(i,j) = a.at(row+i,col+j);
    return c;
}
Matrix traditional(const Matrix& a, const Matrix& b) {
    Matrix c(a.n, a.flat);
    for (int i=0; i<a.n; ++i) for (int k=0; k<a.n; ++k) {
        I aik=a.at(i,k);
        for (int j=0; j<a.n; ++j) c.at(i,j) += aik*b.at(k,j);
    }
    return c;
}
Matrix strassen(const Matrix& a, const Matrix& b, int cutoff) {
    if (a.n<=cutoff) return traditional(a,b);
    int h=a.n/2;
    auto a11=block(a,0,0), a12=block(a,0,h), a21=block(a,h,0), a22=block(a,h,h);
    auto b11=block(b,0,0), b12=block(b,0,h), b21=block(b,h,0), b22=block(b,h,h);
    auto m1=strassen(add(a11,a22),add(b11,b22),cutoff);
    auto m2=strassen(add(a21,a22),b11,cutoff);
    auto m3=strassen(a11,add(b12,b22,-1),cutoff);
    auto m4=strassen(a22,add(b21,b11,-1),cutoff);
    auto m5=strassen(add(a11,a12),b22,cutoff);
    auto m6=strassen(add(a21,a11,-1),add(b11,b12),cutoff);
    auto m7=strassen(add(a12,a22,-1),add(b21,b22),cutoff);
    auto c11=add(add(add(m1,m4),m5,-1),m7);
    auto c12=add(m3,m5), c21=add(m2,m4);
    auto c22=add(add(add(m1,m2,-1),m3),m6);
    Matrix c(a.n,a.flat);
    for (int i=0; i<h; ++i) for (int j=0; j<h; ++j) {
        c.at(i,j)=c11.at(i,j); c.at(i,j+h)=c12.at(i,j);
        c.at(i+h,j)=c21.at(i,j); c.at(i+h,j+h)=c22.at(i,j);
    }
    return c;
}
void emit(double seconds, double peak, I result, bool valid) {
    std::cout.precision(17);
    std::cout << "{\"seconds\":" << seconds << ",\"peak_mib\":" << peak
              << ",\"result\":" << result << ",\"valid\":" << (valid?"true":"false") << "}\n";
}
template<class T> int selection_case(std::size_t n, std::uint64_t seed) {
    if(n>10000000) throw std::invalid_argument("n mayor a 10^7");
    std::vector<T> a(n);
    for (std::size_t i=0; i<n; ++i) {
        a[i]=T(1 + std::uint64_t(i)*9999999 / std::max<std::size_t>(1,n-1));
    }
    std::uint32_t state=std::uint32_t(seed);
    if(!state) state=1;
    for(std::size_t i=n-1;i>0;--i) {
        state^=state<<13; state^=state>>17; state^=state<<5;
        std::swap(a[i],a[state%(i+1)]);
    }
    auto start=Clock::now();
    T result=quickselect(a,n/2+1);
    double seconds=std::chrono::duration<double>(Clock::now()-start).count();
    double peak=peak_mib(); // antes de la verificacion
    std::size_t less=0, equal=0;
    for (T x:a) { less+=x<result; equal+=x==result; }
    bool valid=less<=n/2 && n/2<less+equal;
    emit(seconds,peak,result,valid);
    return valid?0:2;
}
void selftest() {
    for (auto input: std::vector<std::vector<I>>{{5},{3,1,2},{2,2,2,2},{9,8,7,6},{-5,0,-5,8},
            {INT64_MIN,INT64_MAX,0,-1}}) {
        auto ordered=input;
        std::sort(ordered.begin(),ordered.end());
        for (std::size_t k=0; k<input.size(); ++k) {
            auto a=input;
            if (quickselect(a,k+1)!=ordered[k]) throw std::runtime_error("Quickselect fallo");
        }
    }
    for (bool flat:{false,true}) for (int n:{1,2,4,8,16,32,64}) {
        Matrix a(n,flat), b(n,flat);
        for (int i=0;i<n;++i) for(int j=0;j<n;++j) {
            a.at(i,j)=I(mix(i*n+j+42)%21)-10;
            b.at(i,j)=I(mix(i*n+j+43)%21)-10;
        }
        auto x=traditional(a,b), y=strassen(a,b,2);
        for (int i=0;i<n;++i) for(int j=0;j<n;++j)
            if(x.at(i,j)!=y.at(i,j)) throw std::runtime_error("Strassen fallo");
    }
    std::cout << "C++: pruebas de correccion OK\n";
}
int main(int argc,char** argv) {
    try {
        if(argc==2 && std::string(argv[1])=="test") { selftest(); return 0; }
        if(argc!=7) throw std::invalid_argument("Uso: benchmark quickselect|traditional|strassen n bits layout seed cutoff");
        std::string algorithm=argv[1], layout=argv[4];
        std::size_t n=std::stoull(argv[2]); int bits=std::stoi(argv[3]);
        auto seed=std::stoull(argv[5]); int cutoff=std::stoi(argv[6]);
        if(n<1 || cutoff<1) throw std::invalid_argument("n/cutoff invalido");
        if(algorithm=="quickselect") {
            if(bits==32) return selection_case<std::int32_t>(n,seed);
            if(bits==64) return selection_case<I>(n,seed);
            throw std::invalid_argument("bits invalido");
        }
        if((algorithm!="traditional" && algorithm!="strassen") || (layout!="1d" && layout!="2d") || n>4096 || (n&(n-1)))
            throw std::invalid_argument("Caso matricial invalido");
        Matrix a(int(n),layout=="1d"), b(int(n),layout=="1d");
        for(std::size_t i=0;i<n;++i) for(std::size_t j=0;j<n;++j) {
            a.at(i,j)=I(mix(i*n+j+seed)%21)-10;
            b.at(i,j)=I(mix(i*n+j+seed+1)%21)-10;
        }
        auto start=Clock::now();
        auto c=algorithm=="traditional"?traditional(a,b):strassen(a,b,cutoff);
        double seconds=std::chrono::duration<double>(Clock::now()-start).count();
        double peak=peak_mib();
        // Verificacion independiente O(n²): C*1 == A*(B*1); pruebas completas aparte.
        std::vector<I> sums(n);
        for(std::size_t i=0;i<n;++i) for(std::size_t j=0;j<n;++j) sums[i]+=b.at(i,j);
        bool valid=true; I checksum=0;
        for(std::size_t i=0;i<n;++i) {
            I expected=0, actual=0;
            for(std::size_t j=0;j<n;++j) { expected+=a.at(i,j)*sums[j]; actual+=c.at(i,j); }
            valid=valid && expected==actual; checksum+=actual;
        }
        emit(seconds,peak,checksum,valid);
        return valid?0:2;
    } catch(const std::exception& e) { std::cerr<<e.what()<<'\n'; return 1; }
}
