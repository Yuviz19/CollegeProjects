// server 2

const http = require("http");
const fs = require("fs");

const server = http.createServer((req, res) => {
  res.setHeader("Content-Type", "text/plain");
  const writeFile = fs.createWriteStream("uploads/async.bin");

  // the data being sent to another file
  req.pipe(writeFile);

  // also counting bytes of data coming in
  let totalBytes = 0;
  req.on("data", (chunk) => {
    totalBytes += chunk.length;
  });

  writeFile.on("finish", () => {
    console.log("Writing is not finished");
  })

  req.on("end", () => {
    res.end(`${totalBytes} of Bytes were sent`);
  })
});

server.listen(3000);
