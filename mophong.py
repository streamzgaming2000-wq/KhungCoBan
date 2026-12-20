def allocate(blocks, processes, strategy="first"):
    mem = blocks.copy()
    result = []

    for p in processes:
        idx = -1
        if strategy == "first":
            for i, b in enumerate(mem):
                if b >= p:
                    idx = i
                    break
        elif strategy == "best":
            best_size = float("inf")
            for i, b in enumerate(mem):
                if b >= p and b < best_size:
                    best_size = b
                    idx = i
        elif strategy == "worst":
            worst_size = -1
            for i, b in enumerate(mem):
                if b >= p and b > worst_size:
                    worst_size = b
                    idx = i

        if idx != -1:
            result.append((p, idx + 1, mem[idx] - p))
            mem[idx] -= p
        else:
            result.append((p, None, None))

    return result, mem

blocks = [100, 500, 200, 300, 600]
processes = [212, 417, 112, 426]

for mode in ("first", "best", "worst"):
    alloc, rem = allocate(blocks, processes, mode)
    print(f"=== {mode.upper()} FIT ===")
    for p, block_id, leftover in alloc:
        if block_id:
            print(f"Process {p} -> Block {block_id} (Tover {leftover})")
        else:
            print(f"Process {p} -> Không cấp phát được")
    print("Block last:", rem, "\n")
    
