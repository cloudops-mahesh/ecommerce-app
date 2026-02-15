const { Pool } = require('pg');

const pool = new Pool({
  host: process.env.DB_HOST || 'localhost',
  user: process.env.DB_USER || 'ecommerce_user',
  password: process.env.DB_PASS || 'ecommerce_pass',
  database: process.env.DB_NAME || 'ecommerce_db',
  port: 5432,
  max: 20,
  idleTimeoutMillis: 30000,
  connectionTimeoutMillis: 2000,
});

pool.on('error', (err) => {
  console.error('Database error:', err);
});

module.exports = pool;
