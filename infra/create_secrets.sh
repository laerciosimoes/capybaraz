#echo -n "===========" | gcloud secrets create DATABASE_CONNECTION --data-file=-
#echo -n "===========" | gcloud secrets create  FIREBASE_SERVICE_ACCOUNT_KEY --data-file=-
#echo - n ˜=======˜ | gcloud secrets create API_URL --data-file=-

gcloud secrets delete FIREBASE_API_KEY 
gcloud secrets delete FIREBASE_AUTH_DOMAIN
gcloud secrets delete FIREBASE_PROJECT_ID
gcloud secrets delete FIREBASE_STORAGE_BUCKET
gcloud secrets delete FIREBASE_MESSAGING_SENDER_ID
gcloud secrets delete FIREBASE_APP_ID
gcloud secrets delete FIREBASE_MEASUREMENT_ID

echo - n "AIzaSyDvrscynXV4" | gcloud secrets create FIREBASE_API_KEY --data-file=-
echo - n "biohacc.firebaseapp.com" | gcloud secrets create FIREBASE_AUTH_DOMAIN --data-file=-
echo - n "biohacac" | gcloud secrets create FIREBASE_PROJECT_ID --data-file=-
echo - n "bioc.firebasestorage.app" | gcloud secrets create FIREBASE_STORAGE_BUCKET --data-file=-
echo - n "31c1" | gcloud secrets create FIREBASE_MESSAGING_SENDER_ID --data-file=-
echo - n "1:3118211713ce" | gcloud secrets create FIREBASE_APP_ID --data-file=-
echo - n "c" | gcloud secrets create FIREBASE_MEASUREMENT_ID --data-file=-
