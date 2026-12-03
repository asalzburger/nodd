# DES039 isolated PROTOTYPE; no production integration.
cmake_minimum_required(VERSION 3.20)
project(nODDFCALResponsePrototype LANGUAGES CXX)
find_package(DD4hep 1.38 REQUIRED CONFIG COMPONENTS DDCore)
add_library(nODDFCALResponsePrototype SHARED FCAL.cpp)
target_compile_features(nODDFCALResponsePrototype PRIVATE cxx_std_17)
target_link_libraries(nODDFCALResponsePrototype PUBLIC DD4hep::DDCore)
dd4hep_generate_rootmap(nODDFCALResponsePrototype)
