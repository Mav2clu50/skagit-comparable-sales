# Reader

These files read a petition inside the browser. They load only when staff add a petition, and nothing is sent anywhere.

| Files | What they do | Source | License |
|---|---|---|---|
| pdf.min.mjs, pdf.worker.min.mjs, wasm | Open a PDF | pdf.js 6.5.438, Mozilla | Apache 2.0. The parts in wasm are OpenJPEG (BSD), qcms (MIT), and PDFium JBIG2 (BSD) |
| tesseract.min.js, worker.min.js, tesseract-core-simd-lstm.wasm.js | Read typed words from a scan | tesseract.js 7.0.0 | Apache 2.0 |
| eng.traineddata.gz | English for the reader | Tesseract 4.0.0 best int | Apache 2.0 |
