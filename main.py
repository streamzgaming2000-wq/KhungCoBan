"""Giao diện console.
   python main.py          -> so sánh 3 chiến lược
   python main.py best     -> tự gõ lệnh với một chiến lược (first/best/worst)
"""
import sys
from memory import MemoryManager, STRATEGIES


def show(mm, width=60):
    total = sum(b.size for b in mm.blocks)
    bar = "".join(("." if b.free else "#") * max(1, b.size * width // total)
                  for b in mm.blocks)
    print(f"\n[{bar}]   # = đang dùng, . = trống")
    for b in mm.blocks:
        state = "trống" if b.free else f"{b.pid} (xin {b.requested})"
        print(f"  {b.start:>5} - {b.start + b.size - 1:<5} {b.size:>5} KB  {state}")
    s = mm.stats()
    print(f"  Trống {s['free']} KB | {s['holes']} hole | lớn nhất {s['largest']} KB"
          f" | internal {s['internal']} KB | external {s['external']:.1%}")


def textbook_setup(strategy):
    """Tạo 5 hole 100, 500, 200, 300, 600, cách nhau bởi vùng đang dùng 1 KB."""
    mm = MemoryManager(total=1704, strategy=strategy, unit=1)
    for i, size in enumerate([100, 500, 200, 300, 600]):
        mm.allocate(f"H{i}", size)
        if i < 4:
            mm.allocate(f"S{i}", 1)
    for i in range(5):
        mm.free(f"H{i}")
    return mm


def compare():
    for name in STRATEGIES:
        mm = textbook_setup(name)
        print(f"\n===== {name.upper()}-FIT =====")
        for i, size in enumerate([212, 417, 112, 426], start=1):
            ok = mm.allocate(f"P{i}", size)
            print(f"  P{i} xin {size} KB: {'OK' if ok else 'THẤT BẠI'}")
        show(mm)


def interactive(strategy):
    mm = MemoryManager(strategy=strategy)
    print("Lệnh: alloc P1 100 | free P1 | quit")
    while True:
        show(mm)
        cmd = input("> ").split()
        if cmd == ["quit"]:
            break
        if len(cmd) == 3 and cmd[0] == "alloc" and cmd[2].isdecimal():
            if not mm.allocate(cmd[1], int(cmd[2])):
                print("Không cấp phát được (thiếu chỗ, trùng PID hoặc size = 0).")
        elif len(cmd) == 2 and cmd[0] == "free":
            if not mm.free(cmd[1]):
                print("Không tìm thấy PID này.")
        else:
            print("Lệnh không hợp lệ.")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        compare()
    elif sys.argv[1] in STRATEGIES:
        interactive(sys.argv[1])
    else:
        print("Chiến lược phải là: first, best hoặc worst")