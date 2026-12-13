const students = [{ name: 'Amit', attendance: 80 }, { name: 'Riya', attendance: 70 }];

// const getNames = async () => { };
export async function getNames(students) {
  const response = await fetch("http://localhost:3000/eligible",
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify( students )
    }
  );

  // if (!response.ok) {
  //   throw new Error("Unable to fetch the api")
  // }

  const data = await response.json();
  console.log(data);
}
