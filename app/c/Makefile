# Build the C tools natively on the board (gcc 9.3, librknnrt 1.5.0 in /usr/lib).
CFLAGS ?= -O2 -Wall -Wextra -std=gnu11
INC = -I../include

all: ../build/rknn_info

../build/rknn_info: rknn_info.c ../include/rknn_api.h
	mkdir -p ../build
	$(CC) $(CFLAGS) $(INC) $< -o $@ -lrknnrt

clean:
	rm -f ../build/rknn_info
