FROM node:22-alpine
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm install
COPY . .
ENV NEXT_PUBLIC_API_URL=http://127.0.0.1:8096
RUN npm run build
EXPOSE 3006
CMD ["npm", "start", "--", "-p", "3006"]
