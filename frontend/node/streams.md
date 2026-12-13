# Streams

- it is a way of handling large amount of code into smaller peices
- rather than loading entire data set at once

-> approach 1
```js
import fs from "fs";
const data = fs.readFileSync("big.txt");
console.log(data);
```
- whole file is read at once
- stores all contents in data

-> approach 2
- using streams

```js
import fs from "fs";

const stream = fs.createReadStream("big.txt");
stream.on("data", (chunk) => {
  console.log(chunk);
});
```
## Types of Streams

1. Readable - used to read data
2. Writable - used to write data
3. Duplex - used to both read/write
4. Transform - used to read, modify and write the data

## Readable Streams
- allows to read data chunk wise
```js
import { createReadStream } from "fs";
const readStream = createReadStream("big.txt");

// a variable size can also be provided
const readStream = createReadStream("big.txt", {
  highWaterMark: 64 * 1024
});

// on reading the data
readStream.on("data", (chunk) => {
  console.log(chunk);
});

// when the data ends
readStream.on("end", () => {
  console.log("File reading completed");
});

// if error is thrown
readStream.on("error", (err) => {
  console.log(err.message);
});
```

## Writable Streams
- this is used to write large chunks of data to a file

```js
import {createWriteStream} from "fs";
const writeStream = createReadStream("output.txt");

writeStream("Hello");
writeStream(" World");
writeStream.end();

writeStream.on("finish",()=>{
  console.log("Writing is finished");
})
```

## Pipe Command

- this is used to copy the data from one file to another
1. read the file
2. collect all the chunks
3. combine them
4. write everything to the target file

```js
import { createReadStream, createWriteStream } from "fs";

const readStream = createReadStream("big.txt");
const writeStream = createWriteStream("copy.txt");

readStream.pipe(writeStream);
```
