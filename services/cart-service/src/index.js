const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const cartRoutes = require('./routes/cart.routes');

const app = express();
const PORT = process.env.PORT || 3003;

app.use(helmet());
app.use(cors());
app.use(express.json());

app.get('/health', (req, res) => {
  res.json({ status: 'healthy', service: 'cart-service', timestamp: new Date().toISOString() });
});

app.use('/api/cart', cartRoutes);

app.use('*', (req, res) => {
  res.status(404).json({ success: false, message: 'Route not found' });
});

app.listen(PORT, () => console.log(`Cart Service running on port ${PORT}`));
module.exports = app;
