/*
Q8. A DIT faculty member wants to find students who are eligible for the examination.
Write a Node.js server on port 3000 for POST /eligible. The request body is a JSON array
such as [{ name: 'Amit', attendance: 80 }, { name: 'Riya', attendance: 70 }]. Read the body in
chunks, keep only the students with attendance of at least 75 and send their names as
JSON with status 200. Send status 400 if the body is not valid JSON. Then write a client
program that sends this request using fetch and prints the response.
*/

import http from "http";

const server = http.createServer((req, res) => {
  res.setHeader('Content-Type', 'application/json');

  if (req.method == "POST" && req.url == "/eligible") {
    let body = "";
    req.on("data", (chunk) => {
      body += chunk.toString();
    });

    res.on("end", () => {
      try {
        const students = JSON.parse(body);
        const eligibleStudents = students.reduce((acc, s) => {
          if (s.attendace >= 75) {
            acc.push(s.name);
          }

          return acc;
        }, []);

        res.statusCode = 200;
        res.end(JSON.stringify(eligibleStudents));
      } catch (err) {
        res.statusCode = 400;
        res.end("Invalid JSON format")
      }
    })
  } else {
    res.statusCode = 400;
    res.end("Invalid request");
  }
});

server.listen(3000);
