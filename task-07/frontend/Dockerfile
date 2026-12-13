FROM node:20-alpine

WORKDIR /app
COPY package.json .
RUN npm install
COPY frontend.ts index.jade tsconfig.json ./
RUN npm run build

CMD ["sh", "-c", "rm -f /run/kitty/frontend.sock && umask 000 && exec npm start"]
