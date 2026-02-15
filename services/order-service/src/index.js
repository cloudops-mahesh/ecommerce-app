const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const orderRoutes = require('./routes/order.routes');

const app = express();
const PORT = process.env.PORT || 3004;

app.use(helmet());
app.use(cors());
app.use(express.json());

app.get('/health', (req, res) => {
  res.json({ status: 'healthy', service: 'order-service', timestamp: new Date().toISOString() });
});

app.use('/api/orders', orderRoutes);

app.use('*', (req, res) => {
  res.status(404).json({ success: false, message: 'Route not found' });
});

app.listen(PORT, () => console.log(`Order Service running on port ${PORT}`));
module.exports = app;
