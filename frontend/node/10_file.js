/*
Q10. The file students.txt has one student name on every line. Write a program using
fs/promises and try/catch that reads the file, prints the number of students, appends the
name Neha, removes the name Karan (read, change and write back) and prints the final
list.
*/

const fs = require("fs/promises");

try {
  const data = await fs.readFile("student.txt", "utf-8");
  const students = data.split("\n");
  students.push("Neha");
  students = students.filter((s) => s !== "Karan");

  await fs.writeFile("student.txt", students.join("\n"));
  // then print
} catch {}
