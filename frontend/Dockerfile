# Development image: runs the Vite dev server with hot reload.
FROM node:20-slim

WORKDIR /app

# Install dependencies first for better layer caching.
COPY package.json ./
# package-lock.json is optional on first scaffold; copy if present.
COPY package-lock.json* ./
RUN npm install

COPY . .

EXPOSE 5173

CMD ["npm", "run", "dev"]
