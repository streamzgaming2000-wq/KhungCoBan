"""Phần lõi: quản lý bộ nhớ, không in ra màn hình (để sau này gắn GUI)."""
from dataclasses import dataclass
from typing import Optional


@dataclass
class Block:
    start: int
    size: int
    pid: Optional[str] = None   # None nghĩa là vùng trống
    requested: int = 0          # kích thước tiến trình thực sự xin

    @property
    def free(self):
        return self.pid is None


# Mỗi chiến lược nhận danh sách hole ĐỦ LỚN (theo thứ tự địa chỉ) và chọn một
STRATEGIES = {
    "first": lambda holes: holes[0],
    "best": lambda holes: min(holes, key=lambda b: b.size),
    "worst": lambda holes: max(holes, key=lambda b: b.size),
}


class MemoryManager:
    def __init__(self, total=1024, strategy="first", unit=4):
        self.blocks = [Block(0, total)]
        self.choose = STRATEGIES[strategy]
        self.unit = unit        # đơn vị cấp phát, tạo ra internal fragmentation

    def allocate(self, pid, size):
        if size <= 0 or any(b.pid == pid for b in self.blocks):
            return False
        need = (size + self.unit - 1) // self.unit * self.unit
        holes = [b for b in self.blocks if b.free and b.size >= need]
        if not holes:
            return False
        block = self.choose(holes)
        if block.size > need:   # tách phần dư thành hole mới
            rest = Block(block.start + need, block.size - need)
            self.blocks.insert(self.blocks.index(block) + 1, rest)
            block.size = need
        block.pid, block.requested = pid, size
        return True

    def free(self, pid):
        for i, block in enumerate(self.blocks):
            if block.pid == pid:
                block.pid, block.requested = None, 0
                self._coalesce(i)
                return True
        return False

    def _coalesce(self, i):
        #Gộp hole tại vị trí i với hai hàng xóm nếu chúng trống."""
        if i + 1 < len(self.blocks) and self.blocks[i + 1].free:
            self.blocks[i].size += self.blocks.pop(i + 1).size
        if i > 0 and self.blocks[i - 1].free:
            self.blocks[i - 1].size += self.blocks.pop(i).size

    def stats(self):
        holes = [b.size for b in self.blocks if b.free]
        total_free, largest = sum(holes), max(holes, default=0)
        return {
            "free": total_free,
            "holes": len(holes),
            "largest": largest,
            "internal": sum(b.size - b.requested for b in self.blocks if not b.free),
            "external": 1 - largest / total_free if total_free else 0.0,
        }