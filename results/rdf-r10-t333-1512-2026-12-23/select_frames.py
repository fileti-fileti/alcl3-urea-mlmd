"""Copy the frames of an xyz trajectory whose comment step `i = <step>` satisfies
first <= step <= last and step % every == 0, unchanged, in order (stdlib only).
Usage: select_frames.py <in.xyz> <out.xyz> <first> <last> <every>
"""
import re
import sys

STEP = re.compile(r"\bi\s*=\s*(\d+)")


def main(src, dst, first, last, every):
    n_in = n_out = 0
    with open(src) as f, open(dst, "w") as g:
        while True:
            head = f.readline()
            if not head:
                break
            nat = int(head)
            comment = f.readline()
            body = [f.readline() for _ in range(nat)]
            if len(body[-1]) == 0 or not body[-1].endswith("\n"):
                break                                   # truncated last frame
            n_in += 1
            step = int(STEP.search(comment).group(1))
            if first <= step <= last and step % every == 0:
                g.write(head)
                g.write(comment)
                g.writelines(body)
                n_out += 1
    print("{}: {} frames read, {} written (steps {}..{} every {})".format(
        src, n_in, n_out, first, last, every))


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], int(a[2]), int(a[3]), int(a[4]))
