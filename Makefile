GCC = gcc
CFLAGS = -Wall -Wextra -fopenmp
LDFLAGS = -lm

# Nhận diện thao tác qua hệ điều hành: Windows vs MacOS/Linux
ifeq ($(OS), Windows_NT)
	EXT = .exe
	MKDIR = if not exist bin mkdir bin & if not exist results mkdir results
	RM = del /Q /F bin\* 2>nul || true
else
	EXT =
	MKDIR = mkdir -p bin results
	RM = rm -rf bin/*
endif

# Đường dẫn Header
INC_KMEANS = -Isrc/common -Isrc/parallel -Isrc/sequential
INC_DOT = -Isrc/common

# Các file nguồn đùng chung
COMMON = src/common/io.c src/common/timer.c

# Tên các file thực thi đầu ra
BIN_KMEANS_SEQ = bin/kmeans_seq
BIN_KMEANS_PAR = bin/kmeans_par
BIN_DOT_SEQ = bin/dot_seq
BIN_DOT_PAR = bin/dot_par

# === Các target ====
.PHONY: make all kmeans dot clean

all: kmeans

kmeans: $(BIN_KMEANS_SEQ) $(BIN_KMEANS_PAR)

dot: $(BIN_DOT_SEQ) $(BIN_DOT_PAR)

# --- 1. K-MEANS ---
$(BIN_KMEANS_SEQ): src/sequential/main.c src/sequential/kmeans_seq.c $(COMMON)
	@$(MKDIR)
	$(CC) $(CFLAGS) $(INC_KMEANS) $^ -o $@ $(LDFLAGS)

$(BIN_KMEANS_PAR): src/parallel/main.c src/parallel/kmeans_par.c src/sequential/kmeans_seq.c $(COMMON)
	@$(MKDIR)
	$(CC) $(CFLAGS) $(INC_KMEANS) $^ -o $@ $(LDFLAGS)

# --- 2. DOT PRODUCT (Sẵn sàng khi bạn thêm file nguồn) ---
$(BIN_DOT_SEQ): src/common_dot_product/dot_product_seq.c $(COMMON)
	@$(MKDIR)
	$(CC) $(CFLAGS) $(INC_DOT) $^ -o $@ $(LDFLAGS)

$(BIN_DOT_PAR): src/common_dot_product/dot_product_par.c $(COMMON)
	@$(MKDIR)
	$(CC) $(CFLAGS) $(INC_DOT) $^ -o $@ $(LDFLAGS)

# Dọn dẹp file thực thi
clean:
	$(RM)