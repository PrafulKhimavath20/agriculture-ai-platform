CREATE TABLE IF NOT EXISTS fields (
id SERIAL PRIMARY KEY,
country VARCHAR(128),
region VARCHAR(128),
crop VARCHAR(128),
area_ha FLOAT,
sowing_date DATE,
harvest_date DATE,
weather_json JSONB,
yield_est FLOAT,
created_at TIMESTAMP DEFAULT now()
);