FROM node:20-alpine

WORKDIR /app

COPY package.json package-lock.json* ./
RUN npm install

COPY . .

# Environment variables must be set at runtime or build time
ENV NEXT_PUBLIC_API_URL=http://localhost:8080/api/v1

CMD ["npm", "run", "dev"]
