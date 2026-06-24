FROM node:26-alpine AS base
RUN apk add --no-cache libc6-compat vips
WORKDIR /app
RUN corepack enable && corepack prepare pnpm@latest --activate


FROM base AS deps
COPY package.json pnpm-lock.yaml* .npmrc* ./
RUN pnpm install --frozen-lockfile --ignore-scripts

# ── Development Stage (For Local Compose) ─────────────────────────────────────
FROM base AS development
# Bring dependencies into development environment
COPY --from=deps /app/node_modules ./node_modules
COPY . .
ENV PORT=3000
ENV HOSTNAME=0.0.0.0
# Next.js dev server has native hot-reloading built-in
CMD ["pnpm", "run", "dev"]


FROM base AS builder
COPY --from=deps /app/node_modules ./node_modules
COPY . .
ENV NEXT_TELEMETRY_DISABLED=1
RUN pnpm run build

FROM node:26-alpine AS runner
WORKDIR /app

ENV NODE_ENV=production
ENV PORT=8080
ENV HOSTNAME=0.0.0.0

RUN apk add --no-cache curl libc6-compat vips && \
    addgroup -S nextjs && adduser -S nextjs -G nextjs

COPY --from=builder /app/public ./public
COPY --from=builder /app/.next/static ./.next/static
COPY --from=builder /app/.next/standalone ./

RUN chown -R nextjs:nextjs /app

USER nextjs

EXPOSE 8080

CMD ["node", "server.js"]

HEALTHCHECK --interval=1m --timeout=10s --start-period=10s --retries=3 \
  CMD curl -f http://localhost:${PORT}/ || exit 1