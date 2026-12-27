CC = gcc
CFLAGS = -O3 -Wall -Wextra -fopenmp
LDLIBS = -lm

ifeq ($(OS),Windows_NT)
EXT = .exe
SHELL := cmd.exe
MKDIR = if not exist bin mkdir bin
RM_BIN = if exist bin rmdir /s /q bin
else
EXT =
MKDIR = mkdir -p bin
RM_BIN = rm -rf bin
endif

CPPFLAGS += -Isrc/common -Isrc/parallel -Isrc/sequential
COMMON = src/common/io.c src/common/timer.c
KMEANS_COMMON = $(COMMON) src/common/kmeans_init.c
HEADERS = $(wildcard src/common/*.h src/sequential/*.h src/parallel/*.h)

.PHONY: all kmeans dot clean
all: kmeans dot
kmeans: bin/kmeans_seq$(EXT) bin/kmeans_par$(EXT)
dot: bin/dot_seq$(EXT) bin/dot_par$(EXT)

bin:
	$(MKDIR)

bin/kmeans_seq$(EXT): src/sequential/main.c src/sequential/kmeans_seq.c $(KMEANS_COMMON) $(HEADERS) | bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $(filter %.c,$^) -o $@ $(LDFLAGS) $(LDLIBS)

bin/kmeans_par$(EXT): src/parallel/main.c src/parallel/kmeans_par.c src/sequential/kmeans_seq.c $(KMEANS_COMMON) $(HEADERS) | bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $(filter %.c,$^) -o $@ $(LDFLAGS) $(LDLIBS)

bin/dot_seq$(EXT): src/common_dot_product/dot_product_seq.c $(COMMON) $(HEADERS) | bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $(filter %.c,$^) -o $@ $(LDFLAGS) $(LDLIBS)

bin/dot_par$(EXT): src/common_dot_product/dot_product_par.c $(COMMON) $(HEADERS) | bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $(filter %.c,$^) -o $@ $(LDFLAGS) $(LDLIBS)

clean:
	$(RM_BIN)
