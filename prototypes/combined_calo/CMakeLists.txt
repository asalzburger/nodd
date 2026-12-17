# ADR-012 isolated PROTOTYPE, separate from all production exports.
cmake_minimum_required(VERSION 3.20)
project(nODDCombinedForward LANGUAGES CXX)
find_package(DD4hep 1.38 REQUIRED CONFIG COMPONENTS DDCore)
add_library(nODDCombinedForward SHARED Forward.cpp)
target_compile_features(nODDCombinedForward PRIVATE cxx_std_17)
target_link_libraries(nODDCombinedForward PUBLIC DD4hep::DDCore)
dd4hep_generate_rootmap(nODDCombinedForward)
