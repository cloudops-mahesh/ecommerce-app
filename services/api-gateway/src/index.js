const express = require('express');
const { createProxyMiddleware } = require('http-proxy-middleware');
const cors = require('cors');
const helmet = require('helmet');
const morgan = require('morgan');

const app = express();
const PORT = process.env.PORT || 3000;

const USER_SERVICE = process.env.USER_SERVICE_URL || 'http://localhost:3001';
const PRODUCT_SERVICE = process.env.PRODUCT_SERVICE_URL || 'http://localhost:3002';
const CART_SERVICE = process.env.CART_SERVICE_URL || 'http://localhost:3003';
const ORDER_SERVICE = process.env.ORDER_SERVICE_URL || 'http://localhost:3004';

app.use(helmet());
app.use(cors());
app.use(morgan('combined'));

app.get('/health', (req, res) => {
  res.json({
    status: 'healthy',
    service: 'api-gateway',
    timestamp: new Date().toISOString()
  });
});

app.use('/api/users', createProxyMiddleware({
  target: USER_SERVICE,
  changeOrigin: true,
  on: { error: (err, req, res) => res.status(503).json({ success: false, message: 'User service unavailable' }) }
}));

app.use('/api/products', createProxyMiddleware({
  target: PRODUCT_SERVICE,
  changeOrigin: true,
  on: { error: (err, req, res) => res.status(503).json({ success: false, message: 'Product service unavailable' }) }
}));

app.use('/api/cart', createProxyMiddleware({
  target: CART_SERVICE,
  changeOrigin: true,
  on: { error: (err, req, res) => res.status(503).json({ success: false, message: 'Cart service unavailable' }) }
}));

app.use('/api/orders', createProxyMiddleware({
  target: ORDER_SERVICE,
  changeOrigin: true,
  on: { error: (err, req, res) => res.status(503).json({ success: false, message: 'Order service unavailable' }) }
}));

app.use('*', (req, res) => {
  res.status(404).json({ success: false, message: 'Route not found' });
});

app.listen(PORT, () => {
  console.log(`API Gateway running on port ${PORT}`);
});
