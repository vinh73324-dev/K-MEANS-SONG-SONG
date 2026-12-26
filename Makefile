CC = gcc
CFLAGS = -O3 -Wall -Wextra -fopenmp
LDFLAGS = -lm

# Nhận diện thao tác qua hệ điều hành: Windows vs MacOS/Linux
ifeq ($(OS), Windows_NT)
	EXT = .exe
else
	EXT =
endif

ifeq ($(OS),Windows_NT)
MKDIR = cmd.exe /C "if not exist $@ mkdir $@"
else
MKDIR = mkdir -p $@
endif
RM    = rm -rf bin/*

# Đường dẫn Header
INC_KMEANS = -Isrc/common -Isrc/parallel -Isrc/sequential
INC_DOT = -Isrc/common

# Các file nguồn đùng chung
COMMON = src/common/io.c src/common/timer.c
KMEANS_COMMON = $(COMMON) src/common/kmeans_init.c
KMEANS_HEADERS = src/common/kmeans_init.h src/sequential/kmeans_seq.h

# Tên các file thực thi đầu ra
BIN_KMEANS_SEQ = bin/kmeans_seq$(EXT)
BIN_KMEANS_PAR = bin/kmeans_par$(EXT)
BIN_DOT_SEQ = bin/dot_seq$(EXT)
BIN_DOT_PAR = bin/dot_par$(EXT)

# === Các target ====
.PHONY: all kmeans dot clean

all: kmeans dot

kmeans: $(BIN_KMEANS_SEQ) $(BIN_KMEANS_PAR)

dot: $(BIN_DOT_SEQ) $(BIN_DOT_PAR)

bin results:
	@$(MKDIR)

# --- 1. K-MEANS ---
$(BIN_KMEANS_SEQ): src/sequential/main.c src/sequential/kmeans_seq.c $(KMEANS_COMMON) $(KMEANS_HEADERS) src/common/io.h Makefile | bin results
	$(CC) $(CFLAGS) $(INC_KMEANS) $(filter %.c,$^) -o $@ $(LDFLAGS)

$(BIN_KMEANS_PAR): src/parallel/kmeans_par.h src/parallel/main.c src/parallel/kmeans_par.c src/sequential/kmeans_seq.c $(KMEANS_COMMON) $(KMEANS_HEADERS) src/common/io.h Makefile | bin results
	$(CC) $(CFLAGS) $(INC_KMEANS) $(filter %.c,$^) -o $@ $(LDFLAGS)

# --- 2. DOT PRODUCT (Sẵn sàng khi bạn thêm file nguồn) ---
$(BIN_DOT_SEQ): src/common_dot_product/dot_product_seq.c $(COMMON) Makefile | bin results
	$(CC) $(CFLAGS) $(INC_DOT) $(filter %.c,$^) -o $@ $(LDFLAGS)

$(BIN_DOT_PAR): src/common_dot_product/dot_product_par.c $(COMMON) Makefile | bin results
	$(CC) $(CFLAGS) $(INC_DOT) $(filter %.c,$^) -o $@ $(LDFLAGS)

# Dọn dẹp file thực thi
clean:
	$(RM)