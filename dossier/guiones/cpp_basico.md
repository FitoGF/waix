# cpp_basico — C++ básico con pruebas (clang++ local + nube)
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (3/3 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir CMakeLists.txt, test con Catch2 (header-only) y workflow que compila en Linux/macOS/Windows (clang/MSVC).
- Componentes: `suma.cpp`, `par.cpp`, `hola_cpp.cpp`, `CMakeLists.txt` (nuevo), `test_cpp.cpp` (nuevo), `.github/workflows/cpp.yml` (nuevo).
- Pasos para el modelo local de 0,5B:
  1. Crear `CMakeLists.txt`: `cmake_minimum 3.16`, `project(waix_cpp)`, `add_executable(suma suma.cpp)`, `add_executable(par par.cpp)`, `add_executable(hola hola_cpp.cpp)`, `enable_testing()`, `add_test(suma suma)`, `add_test(par par)`.
  2. Crear `test_cpp.cpp`: incluye `catch2/catch_test_macros.hpp` (descargado en CI), tests para `suma` (stdin→stdout), `par`, `hola`.
  3. Crear `.github/workflows/cpp.yml`: matrix `os: [ubuntu-latest, macos-latest, windows-latest]`; steps: checkout, install catch2 (FetchContent), `cmake -B build`, `cmake --build build`, `ctest --test-dir build`.
  4. Añadir `clang-format` check en workflow (opcional).
  5. Documentar en `README.md` cómo compilar local: `cmake -B build && cmake --build build`.
- Pruebas:
  - `cmake -B build && cmake --build build` → 3 ejecutables.
  - `./build/suma` con input "1 2 3" → "6\n".
  - `ctest` pasa 2 tests (suma, par).
  - Workflow verde en 3 OS.
- Criterio de terminado: Badge "C++ CI" en repo; FitoGF en app (Proyectos → cpp_basico) ve "Compilación OK en 3 plataformas".
- Riesgos y cómo evitarlos: Catch2 header-only → FetchContent en CMake (sin instalar); `ctest` rápido; Windows usa MSVC, macOS clang, Linux g++/clang; cachear `~/.cmake` en CI.

