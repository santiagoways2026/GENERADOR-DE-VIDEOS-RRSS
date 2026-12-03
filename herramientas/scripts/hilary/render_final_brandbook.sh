set -e
E=/home/user/GENERADOR-DE-VIDEOS-RRSS/video/out/entrega
cd /home/user/GENERADOR-DE-VIDEOS-RRSS/video
rm -rf /tmp/react-motion-render* /tmp/remotion-* 2>/dev/null || true
npx remotion render HilaryYT-v1-recursos-brandbook /home/user/trabajo/hil1/h1-final-brandbook-1080p.mp4 --codec=h264 --crf=20 --concurrency=4 --log=error
echo BB1080_OK
ffmpeg -v error -y -i /home/user/trabajo/hil1/h1-final-brandbook-1080p.mp4 -vf scale=1280:720 -c:v libx264 -preset fast -crf 25 -maxrate 3M -bufsize 6M -c:a aac -b:a 160k -movflags +faststart $E/hilary-1-portuguese-coastal-camino-final-cierre-brandbook-720p.mp4
echo TODO_OK
