/*
Q9. The file marks.txt has one student on every line in the form name,marks (for example
Amit,80). Write two programs that read this file, one using readFileSync() and one using
readFile(), and print the name and marks of the topper. Print Start before and End after
the read in both programs and write the output order of each.
*/
// using readFileSync()

import fs from "fs";

console.log("Started");
const content = fs.readFileSync("marks.txt", "utf-8");
const line = content.split("\n");
const detail = {};
line.forEach((l) => {
  const [ name, marks ] = l.split(',');
  detail.name = Number(marks);
});

let maxName = null;
let maxMarks = -Infinity;
for (const name in detail) {
  if (detail[name] > maxMarks) {
    maxMarks = detail[name];
    maxName = name;
  }
}

// then return the maxMarks and maxName

// using readFile

fs.readFile("marks", "utf-8", (err, data) => {
  if (err) {
    console.log(err);
    throw new Error(err);
  }

  // then the same code

})
