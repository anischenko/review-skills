const express = require('express');
const quoteService = require('../services/quoteService');
const quoteStore = require('../db/quoteStore');

const router = express.Router();

router.post('/', async (req, res) => {
  const quote = await quoteService.createQuote(req.body);
  res.status(201).json(quote);
});

router.get('/recent', async (req, res) => {
  const rows = await quoteStore.listRecent(20);
  res.json(rows);
});

router.get('/:id', async (req, res) => {
  const quote = await quoteService.getQuote(req.params.id);
  if (!quote) return res.sendStatus(404);
  res.json(quote);
});

module.exports = router;
