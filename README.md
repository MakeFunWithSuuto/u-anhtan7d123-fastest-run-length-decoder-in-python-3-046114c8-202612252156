# Fastest Run-Length Decoder in Python 3.13

[![make.fun](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![Rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/MakeFunWithSuuto/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8-202612252156/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![Reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/MakeFunWithSuuto/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8-202612252156/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

Python 3.13 standard-library-only run-length decoder for [make.fun](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8).

## Approach

- Uses `posix` direct file descriptors and `posix.writev` for minimal I/O overhead.
- Converts run-length input directly into `_struct.Struct` `<count>s` format strings via `bytes.translate`.
- Dispatches chunked `Struct.pack` calls using generated Python 3.13 vectorcall bytecode over pre-allocated letter buffers (`R0=8192`) with NUL-byte detection fallback for runs longer than `R0`.
- Exits via `posix._exit(0)` after flushing output to avoid unnecessary interpreter teardown overhead.
