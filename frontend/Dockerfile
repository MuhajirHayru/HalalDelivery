FROM node:20-slim

WORKDIR /app/frontend

COPY frontend/package*.json ./
RUN npm ci --only=production

COPY frontend/ .

RUN npm run build

EXPOSE 5173

CMD ["npm", "run", "preview"]