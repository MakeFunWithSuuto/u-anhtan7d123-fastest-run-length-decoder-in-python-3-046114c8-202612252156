import posix


def _write_all(fd, parts):
    total = 0
    for p in parts:
        total += len(p)
    written = posix.writev(fd, parts)
    if written < total:
        mv = memoryview(b"".join(parts))
        while written < total:
            written += posix.write(fd, mv[written:])


def _main():
    env = posix.environ
    in_dir = env.get(b"MAKEFUN_INPUT_DIR", b"/input")
    out_dir = env.get(b"MAKEFUN_OUTPUT_DIR", b"/output")
    names = posix.listdir(in_dir)
    name = names[0] if len(names) == 1 else next(f for f in names if f.endswith(b".in"))

    in_fd = posix.open(in_dir + b"/" + name, posix.O_RDONLY)
    sz = posix.fstat(in_fd).st_size
    data = posix.read(in_fd, sz if sz > 0 else 524288)
    if len(data) < sz:
        chunks = [data]
        rem = sz - len(data)
        while rem > 0:
            more = posix.read(in_fd, rem)
            if not more:
                break
            chunks.append(more)
            rem -= len(more)
        data = b"".join(chunks)

    end = len(data) - 1 if data[-1] == 10 else len(data)
    out_fd = posix.open(
        out_dir + b"/" + name[:-3] + b".out",
        posix.O_WRONLY | posix.O_CREAT | posix.O_TRUNC,
        0o666,
    )

    if end < 256:
        parts = []
        i = 0
        while i < end:
            ch = data[i : i + 1]
            j = i + 1
            while j < end and data[j] < 97:
                j += 1
            parts.append(ch * int(data[i + 1 : j]))
            i = j
        parts.append(b"\n")
        _write_all(out_fd, parts)
        posix._exit(0)

    from _struct import Struct

    r0 = 8192
    chunk_bytes = 3500
    max_pairs = chunk_bytes // 2 + 16

    to_s = b"s" * 48 + b"0123456789" + b"s" * 198
    to_idx = b"\x00" * 97 + bytes(range(26)) + b"\x00" * 133

    all_fmt = data.translate(to_s)
    if end == len(data):
        all_fmt += b"s"
    all_lets = memoryview(data.translate(to_idx, b"0123456789\n"))

    bufs = tuple(bytes((97 + i,)) * r0 for i in range(26))

    def _template(pack):
        return pack(0)

    fn_type = type(_template)
    base_code = _template.__code__.replace(
        co_consts=bufs,
        co_stacksize=max_pairs + 4,
        co_linetable=b"",
        co_exceptiontable=b"",
    )
    empty = {}
    fill12 = b"\x53\x00" * 6
    code_buf = bytearray(b"\x95\x00\x55\x00\x22\x00" + b"\x53\x00" * max_pairs + fill12)
    code_mv = memoryview(code_buf)

    parts = []
    pos = 1
    lpos = 0
    fmt_end = len(all_fmt)
    find_s = all_fmt.find

    while pos < fmt_end:
        nxt = pos + chunk_bytes
        if nxt >= fmt_end:
            cut = fmt_end
        else:
            idx = find_s(115, nxt)
            cut = idx + 1 if idx >= 0 else fmt_end

        fmt = all_fmt[pos:cut]
        n = fmt.count(115)
        code_end = 6 + 2 * n
        code_buf[7:code_end:2] = all_lets[lpos : lpos + n]
        lpos += n

        if n < 256:
            tail = bytes((53, n, 0, 0, 0, 0, 0, 0, 36, 0))
            tlen = 10
        else:
            tail = bytes((71, n >> 8, 53, n & 255, 0, 0, 0, 0, 0, 0, 36, 0))
            tlen = 12

        code_buf[code_end : code_end + tlen] = tail
        co_bytes = code_mv[: code_end + tlen].tobytes()
        code_buf[code_end : code_end + tlen] = fill12[:tlen]

        out = fn_type(base_code.replace(co_code=co_bytes), empty)(Struct(fmt).pack)
        if b"\x00" in out:
            b = bytearray(out)
            i = b.find(0)
            r = b.rfind(0) + 1
            if b.count(0, i, r) == r - i:
                b[i:r] = b[i - 1 : i] * (r - i)
            else:
                blen = len(b)
                while i != -1:
                    j = blen - len(b[i:].lstrip(b"\x00"))
                    b[i:j] = b[i - 1 : i] * (j - i)
                    i = b.find(0, j)
            out = b
        parts.append(out)
        pos = cut

    parts.append(b"\n")
    _write_all(out_fd, parts)
    posix._exit(0)


_main()

