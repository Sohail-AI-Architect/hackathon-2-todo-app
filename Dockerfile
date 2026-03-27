# Hugging Face Spaces Backend Dockerfile
# Node.js 18 with port 7860

FROM node:18-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy package files
COPY frontend/package*.json ./

# Install dependencies
RUN npm install

# Copy frontend application code
COPY frontend/. .

# Copy production environment variables
COPY frontend/.env.local ./

# Build the Next.js application
RUN npm run build

# Expose port 7860 (required for Hugging Face Spaces)
EXPOSE 7860

# Set environment variables
ENV NODE_ENV=production
ENV PORT=7860
ENV HOSTNAME=0.0.0.0

# Start the application
CMD ["npm", "start"]
