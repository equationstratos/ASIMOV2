M=$(python3 -c "import mujoco,os;print(os.path.dirname(mujoco.__file__))")
g++ -O3 -march=native -ffast-math -fno-finite-math-only -shared -fPIC -std=c++17 env.cpp -o env_n.so -I$M/include -L$M -l:libmujoco.so.4.2.0 -Wl,-rpath,$M -lpthread
mv env_n.so env.so
