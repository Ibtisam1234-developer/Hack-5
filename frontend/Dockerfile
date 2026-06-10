# Use a newer Node image for Next.js 16 compatibility
FROM node:22-alpine AS deps
WORKDIR /app
COPY package*.json ./
RUN npm install

COPY . .
RUN npm run build

FROM node:22-alpine AS runner
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY --from=deps /app/.next ./.next
COPY --from=deps /app/public ./public
COPY --from=deps /app/package.json ./package.json

EXPOSE 3000
CMD ["npm", "start"]
