# MongoDB Atlas Setup Guide

## Step 1: Create MongoDB Atlas Account

1. Go to [MongoDB Atlas](https://www.mongodb.com/cloud/atlas/register)
2. Sign up for a free account
3. Verify your email address

## Step 2: Create a Cluster

1. Click "Build a Database"
2. Choose **FREE** tier (M0 Sandbox)
3. Select your preferred cloud provider and region
4. Click "Create Cluster"
5. Wait for cluster to be created (2-3 minutes)

## Step 3: Create Database User

1. Go to "Database Access" in the left sidebar
2. Click "Add New Database User"
3. Choose "Password" authentication
4. Enter username and password (save these!)
5. Set privileges to "Read and write to any database"
6. Click "Add User"

## Step 4: Whitelist IP Address

1. Go to "Network Access" in the left sidebar
2. Click "Add IP Address"
3. Click "Allow Access from Anywhere" (for development)
   - Or add your specific IP address for production
4. Click "Confirm"

## Step 5: Get Connection String

1. Go to "Database" in the left sidebar
2. Click "Connect" on your cluster
3. Choose "Connect your application"
4. Select "Node.js" as driver
5. Copy the connection string

It will look like:
```
mongodb+srv://<username>:<password>@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
```

## Step 6: Configure Backend

1. Open `backend/.env` file
2. Replace `MONGODB_URI` with your connection string
3. Replace `<username>` with your database username
4. Replace `<password>` with your database password
5. Add database name after `.net/`:
   ```
   mongodb+srv://username:password@cluster0.xxxxx.mongodb.net/cyberbullying-detector?retryWrites=true&w=majority
   ```

## Step 7: Generate JWT Secret

Generate a random string for JWT_SECRET:

**Option 1: Using Node.js**
```bash
node -e "console.log(require('crypto').randomBytes(64).toString('hex'))"
```

**Option 2: Using PowerShell**
```powershell
-join ((65..90) + (97..122) + (48..57) | Get-Random -Count 64 | % {[char]$_})
```

Copy the generated string and paste it as `JWT_SECRET` in `.env`

## Example .env File

```env
MONGODB_URI=mongodb+srv://myuser:mypassword123@cluster0.abc123.mongodb.net/cyberbullying-detector?retryWrites=true&w=majority
JWT_SECRET=a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0u1v2w3x4y5z6
PORT=4000
NODE_ENV=development
ML_API_URL=http://localhost:5000
FRONTEND_URL=http://localhost:3000
```

## Step 8: Test Connection

```bash
cd backend
npm install
npm start
```

You should see:
```
✓ MongoDB Connected: cluster0-shard-00-00.xxxxx.mongodb.net
✓ Database: cyberbullying-detector
✓ Server running on port 4000
```

## Troubleshooting

### Connection Error
- Check username and password are correct
- Ensure IP address is whitelisted
- Verify connection string format

### Authentication Failed
- Make sure database user has correct permissions
- Check password doesn't contain special characters (or URL encode them)

### Network Error
- Check your internet connection
- Verify firewall isn't blocking MongoDB Atlas
- Try "Allow Access from Anywhere" in Network Access

## Security Notes

- **Never commit `.env` file to version control**
- Use strong passwords for database users
- In production, whitelist only specific IP addresses
- Rotate JWT secret regularly
- Use environment-specific configurations
