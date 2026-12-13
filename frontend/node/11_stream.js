/*
Q11. Write a program that reads the file big.txt using createReadStream with a chunk size
of 64 KB. It must count the number of chunks, the total bytes and the total number of
lines (count the newline characters in every chunk), print the three values when the file
ends, and handle the error event. Then write one more line of code that copies big.txt to
copy.txt using pipe().
*/
import { createReadStream, createWriteStream } from "fs";

const readFile = createReadStream("big.txt", {
  highWaterMark: 64 * 1024
});
const writeFile = createWriteStream("copy.txt");

let chunkNumber = 0;
let totalBytes = 0;
let totalLine = 0;

readFile.on("data", (chunk) => {
  chunkNumber++;
});

readFile.on("end", () => {
  totalBytes += chunk.length;
  for (const byte in chunk.toString()) {
    if (byte === "\n") {
      totalLine++;
    }
  }
});

/// then print

// pipe
readFile.pipe(writeFile);
