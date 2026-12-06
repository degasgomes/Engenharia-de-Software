# docker compose: servidor do Vite, com recarregamento e proxy para o back-end.
FROM node:20-alpine AS desenvolvimento
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
EXPOSE 5173
CMD ["npm", "run", "dev"]

FROM desenvolvimento AS compilacao
RUN npm run build

# Job de deploy da CI: o site compilado servido pelo nginx, que reencaminha /api e /media
# para o back-end (BACKEND_URL, definido no alojamento).
FROM nginx:1.27-alpine AS producao
ENV PORT=80 BACKEND_URL=http://backend:8000
COPY nginx.conf.template /etc/nginx/templates/default.conf.template
COPY --from=compilacao /app/dist /usr/share/nginx/html
EXPOSE 80
