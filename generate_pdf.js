const markdownpdf = require("markdown-pdf")

markdownpdf().from("script.md").to("Interview_Loom_Script.pdf", function () {
  console.log("Done")
})
