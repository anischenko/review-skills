const express = require('express');
const quotes = require('./routes/quotes');

const app = express();
app.use(express.json());
app.use('/quotes', quotes);

const port = process.env.PORT || 3000;
app.listen(port, () => {
  console.log(`parcelquote listening on ${port}`);
});
