# File Handling

- a means to perform file handling stuff
eg.
  - Creating a file.
  - Reading a file.
  - Writing data into a file.
  - Appending data.
  - Deleting a file.
  - Renaming a file.
  - Reading large files using streams.

- it is done by the file system module (fs)
```js
// CommonJS
const fs = require("fs");

// ES Modules
import fs from "fs";
```
## READING FILES

- there are 3 different ways to read a file

1. Synchronous methods
  Blocking
  Execution waits until the file operation finishes.

Example: fs.readFileSync()


2. Callback-based asynchronous methods
  Non-blocking
  Execution continues while the file operation happens.

Example: fs.readFile()


3. Promise-based methods
  Non-blocking
  Uses Promises and works with async/await.

Example: fs/promises

- reading a file in different formats

### readFileSync()

- This reads a file synchronously.
```js
import fs from "fs";

const data = fs.readFileSync("students.txt", "utf-8");

console.log(data);
```
- this reads the data directly
- the whole program stalls while this is running

### readfile

- this reads the data asynchronously
```js
import fs from "fs";

fs.readFile("students.txt", "utf-8", (err, data) => {
  if (err) {
    console.log(err);
    return;
  }
  console.log(data);
});
```
- as observed, it takes a callback as one of the arguments

### readfile (promise verion)

- this is the modern way to using promises
```js
import fs from "fs/promises";

const data = await fs.readFile("students.txt", "utf-8");

console.log(data);
```
- since it uses promises, it is better to use try/catch blocks

## WRITING FILES

- method => writeFile()

```js
import fs from "fs";

fs.writeFile("notes.txt", "Learning Node.js", (err) => {
  if (err) {
    console.log(err);
    return;
  }
  console.log("File written successfully");
});
```

- other variants
  - fs.writeFileSync("notes.txt", "Learning Node.js");
  - await fs.writeFile("notes.txt", "Learning Node.js"); (using promise)

#NOTE -> if a file is not there, it will create it 
#NOTE -> if there is data in the file previously, it will be overwritten

## APPENDING TO FILE

- to append to a file, method appendFile()
```js
import fs from "fs";

fs.appendFile("students.txt", "\nArjun", (err) => {
  if (err) {
    console.log(err);
    return;
  }
  console.log("Student added");
});
```

- other varients -> 
  - fs.appendFileSync("students.txt", "\nArjun");
  - await fs.appendFile("students.txt", "\nArjun"); (using promise)

## DELETING A FILE

- to delete a file, method - unlink("file_name")

```js
fs.unlink("notes.txt", (err) => {
  if (err) {
    console.log(err);
    return;
  }
  console.log("File deleted");
});
```
- other varients
  - fs.unlinkSync("student.txt");
  - async fs.unlink("student.txt"); (using promise)

- Operation	Method
  Check if path exists	fs.existsSync()
  Get file information	fs.stat()
  Rename a file	fs.rename()
  Copy a file	fs.copyFile()
  Create directory	fs.mkdir()
  Remove directory	fs.rmdir() / fs.rm()
  Read directory contents	fs.readdir()
