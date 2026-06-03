# PDF Form Data Extractor API

A Python-based FastAPI service to extract interactive form fields from fillable PDF files into structured JSON. This repository is configured to be deployed as a Serverless Function on **Vercel** and is ready for use in **Microsoft Power Automate**.

---

## Folder Structure

```
├── api/
│   └── index.py         # Main FastAPI application (Vercel Serverless Function entrypoint)
├── Example.pdf          # Sample fillable PDF form for testing
├── local_test.py        # CLI helper to parse PDF forms locally
├── requirements.txt     # Python dependencies
└── vercel.json          # Vercel deployment routing configuration
```

---

## Local Setup & Testing

### 1. Extract PDF data in the command line
You can parse a fillable PDF form directly on your machine:
```bash
# Verify parsing works against Example.pdf
python local_test.py Example.pdf
```

### 2. Run the API server locally
To start the FastAPI web server locally:
```bash
# Install dependencies (if not already installed)
pip install -r requirements.txt

# Start the uvicorn development server
python -m uvicorn api.index:app --reload
```
Once running, you can visit the interactive API documentation at:
👉 **[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)**

To test the extraction endpoint locally:
```bash
curl.exe -X POST -F "file=@Example.pdf" http://127.0.0.1:8000/extract
```

---

## Vercel Deployment Guide

Vercel provides a free tier that supports hosting Python serverless functions. Here are the two easiest ways to deploy:

### Option A: Deploy via GitHub (Recommended)
1. Initialize a Git repository in this folder:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   ```
2. Create a new repository on **GitHub** and push your code there.
3. Log in to [Vercel](https://vercel.com).
4. Click **Add New** > **Project** and import your GitHub repository.
5. Vercel will automatically detect the Python configuration and deploy your app.
6. Once deployed, Vercel will provide a public URL (e.g. `https://your-project.vercel.app`).

### Option B: Deploy via Vercel CLI
1. Install the Vercel CLI:
   ```bash
   npm install -g vercel
   ```
2. Log in and deploy from your command line:
   ```bash
   vercel
   ```
3. Follow the prompts. It will build and deploy the application and give you a public URL.

---

## Microsoft Power Automate Integration

Once your API is hosted on Vercel, you can easily call it from a Power Automate flow using the **HTTP** action.

### Step 1: Add the "HTTP" Action
Create your Power Automate cloud flow (e.g., triggered when a new file is created in a SharePoint folder), and add the **HTTP** action:
* **Method**: `POST`
* **URI**: `https://your-project.vercel.app/extract` (Replace with your actual Vercel deployment URL)
* **Headers**:
  * `Accept`: `application/json`
* **Body**: Select the file content from SharePoint. Since this endpoint expects `multipart/form-data` for a file upload, Power Automate handles this seamlessly when passing binary content using form-data.
  
  > [!TIP]
  > To send a file to a multipart form API in Power Automate without manual multipart boundaries:
  > In the **Body** field of the HTTP Action, select **Form-Data** format (click the icon next to the body field to switch to key-value fields if in basic view) or pass a JSON payload representing the form body:
  > ```json
  > {
  >   "$content-type": "multipart/form-data",
  >   "$multipart": [
  >     {
  >       "headers": {
  >         "Content-Disposition": "form-data; name=\"file\"; filename=\"@{triggerOutputs()?['body/Name']}\""
  >       },
  >       "body": @{outputs('Get_file_content')?['body']}
  >     }
  >   ]
  > }
  >   ```

### Step 2: Add "Parse JSON" Action
To make the extracted fields easily selectable in subsequent flow actions, add a **Parse JSON** action:
* **Content**: Body of the HTTP response.
* **Schema**: Use the schema below (copied from the successful API response):

```json
{
  "type": "object",
  "properties": {
    "success": { "type": "boolean" },
    "filename": { "type": "string" },
    "fields_extracted": { "type": "integer" },
    "data": {
      "type": "object",
      "properties": {
        "Applicant Company": { "type": ["string", "null"] },
        "Applicant Address": { "type": ["string", "null"] },
        "Applicant Contact": { "type": ["string", "null"] },
        "Applicant Phone": { "type": ["string", "null"] },
        "Applicant Email": { "type": ["string", "null"] },
        "Leaseholder Company": { "type": ["string", "null"] },
        "Leaseholder Address": { "type": ["string", "null"] },
        "Leaseholder Contact": { "type": ["string", "null"] },
        "Leaseholder Phone": { "type": ["string", "null"] },
        "Leaseholder Email": { "type": ["string", "null"] },
        "Site Lot": { "type": ["string", "null"] },
        "Site Address": { "type": ["string", "null"] },
        "Devt Description": { "type": ["string", "null"] },
        "Devt Reason": { "type": ["string", "null"] },
        "Devt Current": { "type": ["string", "null"] },
        "Devt Timing": { "type": ["string", "null"] },
        "Devt Cost": { "type": ["string", "null"] },
        "Invoice": { "type": ["string", "null"] },
        "PO": { "type": ["string", "null"] },
        "Date": { "type": ["string", "null"] }
      }
    }
  }
}
```

Now, you can use the values (e.g. `Applicant Company`, `Devt Cost`) as dynamic content in SharePoint, Excel, Email, or Microsoft Teams notifications!
