# Hugging Face Spaces Backend Dockerfile
# Node.js 20 with port 7860 (required for Next.js 16+)

FROM node:20-slim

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

# Set production environment variable for build
ENV NEXT_PUBLIC_API_URL=https://mahumsohail7890-todo-backend.hf.space

# Build the Next.js application
RUN npm run build

# Expose port 7860 (required for Hugging Face Spaces)
EXPOSE 7860

# Set environment variables
ENV NODE_ENV=production
ENV PORT=7860
ENV HOSTNAME=0.0.0.0
ENV NEXT_PUBLIC_API_URL=https://mahumsohail7890-todo-backend.hf.space

# Start the application
CMD ["npm", "start"]
