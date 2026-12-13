// server 1
const http = require("http");
const fs = require("fs");

const server = http.createServer((req, res) => {
  res.setHeader("Content-Type", "text/plain");

  let chunks = []
  let byteNumber = 0;
  req.on("data", (chunk) => {
    chunks.push(chunk);
    byteNumber += chunk.length;
  })

  // on server end
  req.on("end", () => {
    const buff = Buffer.concat(chunks);
    fs.writeFileSync("uploads/sync.bin", buff);
    res.end(`Total number of bytes: ${byteNumber}`);
  });
});

server.listen(3000);

// server 2
