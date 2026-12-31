# Whole files, and crashes that come only once

Read before a release, and as soon as something crashes once and never again, or on an absurd number.

Contents: first question · recognising a flipped bit · proving it · where damage hides · checks from source to package · with faulty memory and no repair in sight · what to say to the owner · what the checks cannot see

## First question: code or computer?

A real fault in the code comes back: same seed, same place, or at least the same function. Suspect the computer when

- the crashes have nothing in common: today the modelling program, tomorrow the editor, then the compiler;
- each runs through when started again unchanged;
- the numbers are absurd: an index of 288 quadrillion, a pointer that is almost right.

Two or three such crashes in one day on a computer under full load are worth an hour of looking, before anybody rewrites code for them.

## Recognising a flipped bit

Write down the number, in hexadecimal. `288230376151711744` is `0x0400000000000000`, exactly bit 58. `288230376169309659` is the same bit on top of a perfectly normal index. A pointer `0x040001e583ac94b0` is a normal pointer with bit 58 set.
`scripts/one_bit.py` says it for a number, or for two files that should be equal: which bytes differ, in which bit, and whether one single bit explains it.

One such number is chance. **The same bit in different programs is a fault of the memory** (or its connection, or its speed setting). Collect: time, program, number, bit, what else was running. Four cases with the same bit convinced us.

## Proving it

- Repeatable work is the best test: do the same thing twice and compare. A simulation with a fixed seed, a compressed texture made from the same source, a package built twice.
- **Compare three times before you blame a file.** On such a computer the check itself can slip. What differs once was the check; what differs every time is damage.
- Test under load, with most of the memory in use. Ours showed nothing in a quiet minute and one wrong pixel in five minutes at full load.
- A proper memory test from a stick before the system starts (MemTest86) settles it, and only that. It needs the computer for a night, so it is the owner's decision.
- Memory that runs faster than its standard speed (profiles called XMP or EXPO) is the most frequent reason. Going back to the standard speed costs a few per cent and is the first thing to try. **Never change it yourself**: settings of the computer belong to the owner.

## Where damage hides

A crash is the harmless case. The bad one is silent: one wrong value in a finished model, saved with a **correct** checksum, because it was already wrong when the sum was calculated.
So a checksum proves that a file has not changed since it was written. It does not prove that what was written was right. You need both kinds:

| Question | Check |
|---|---|
| Has the file changed on disk or while copying? | checksums |
| Does the imported asset say the same as its source? | compare the content: each pixel, sample, point, key |
| Did the computer convert or compress it rightly? | do it a second time and compare |

## Checks from source to package

In the order in which things are made. All of them run by themselves in the hand-over command; a check that somebody has to remember is not one.

1. **Delivery of a model:** opens, no absurd coordinates, normals of length 1, weights that add up to 1, expected number of triangles.
2. **Import:** content of the asset against the source file. In Unreal the pictures inside an asset are stored with a filter (difference to the row above) and packed, sounds likewise, so compare after unpacking; meshes are easiest through a small editor command that writes points and triangles to a file.
   In the formats we used, meshes keep the order of points; the axis Y is mirrored; normals are normalised on import. Expect a tolerance of 1e-4, for rotations near straight up 1e-3.
3. **Asset files:** in Unreal 5.x every `.uasset` holds a checksum of itself and one for each payload. Calculating them again for a whole project takes about a minute.
4. **Cache of finished data** (compressed textures, meshes): make everything anew and compare. Five minutes for us. A damaged entry otherwise goes into every package from now on.
5. **Containers of the package:** they carry a checksum for every piece.
6. **Pack twice** and compare piece by piece. If the build is repeatable, any difference is a fault. Ours was, 5138 pieces of 5138.
7. **The folder that a person gets:** a list of checksums beside it. Weeks later you can say in a minute whether a strange report comes from a damaged copy.

If pieces differ and have the same size, look inside before you suspect anything. Ours once differed in 106 animations: the engine had written a name with a capital letter in one run and without in the other, everything else was equal.
And keep the checks out of the way of the work: the check of the cache had left its own results in the folder from which the next package was made.

**Test the checks.** Turn single bits over in copies of good files and see whether each is found. When our import check finally ran clean, this showed two gaps: it did not look at one kind of value at all, and it excused damage whenever the source file was newer.
**Start two of them at the same time, too.** Ours wrote its intermediate files into one shared folder; the second run cleared it, and the first reported 31 good animations as broken. A folder for each process ended it. And give "I could not read it" its own word: it says nothing about the file, but counted as "differs" it sends somebody to repair what is whole.
And read the first result with suspicion the other way round: "everything differs" means the check does not understand the format yet.

## With faulty memory and no repair in sight

The owner may prefer not to touch the computer in the middle of a project. That is a reasonable decision; then protect the results:

- Keep the sources. Whatever is found wrong is simply made or imported again.
- Check new files soon and often, at the lowest priority, instead of everything at the end.
- Treat a one-off crash of a tool as "start again" (once, automatically), and keep its message. Twice the same place is a real fault.
- For the version that counts: all checks in a row, everything packed twice, and as little else running as possible.

## What to say to the owner

Short, without blame, with what it means for them: "Your computer now and then turns over a single bit in its memory. That explains the odd crashes of today, also in programs that are not ours. Nothing you have is damaged as far as we can check, and we check. If you want it cured: ...
It is your decision." Say how sure you are, and do not ask again after a no.

## From the side of the rules

- A repeatable simulation is a memory test for free: the same seed played a hundred times has to give a hundred equal records.
- When a measurement of thousands of matches contains a single absurd row, look at the row before you explain it.

## What the checks cannot see

A value that was already wrong in the source file; anything that is wrong the same way twice; a picture that is technically whole and shows the wrong thing. For the last one somebody has to look.
