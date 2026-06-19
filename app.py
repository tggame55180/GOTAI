import streamlit as st
import requests
import time

st.set_page_config(page_title="AI Image-to-Video Generator", page_icon="🎬", layout="centered")

st.title("🎬 AI Image-to-Video Generator")
st.write("แปลงรูปภาพนิ่งของคุณให้กลายเป็นวิดีโอเคลื่อนไหวสุดเท่ด้วย AI")

# ดึง API Key จาก Secrets
api_key = st.secrets.get("STABILITY_API_KEY")

if not api_key:
    st.error("❌ ไม่พบ API Key! กรุณาตั้งค่า STABILITY_API_KEY ในหน้า Advanced settings (Secrets) ของ Streamlit ก่อนนะครับ")
else:
    uploaded_file = st.file_uploader("📸 เลือกรูปภาพของคุณที่นี่ (รองรับ JPG, PNG)", type=["jpg", "jpeg", "png"])

    if uploaded_file:
        st.image(uploaded_file, caption="รูปภาพที่อัปโหลด", use_container_width=True)
        
        # ตัวเลือกปรับแต่ง
        motion_bucket_id = st.slider("🚀 ระดับความแรงของการเคลื่อนไหว (Motion Bucket ID)", min_value=1, max_value=255, value=127)
        
        if st.button("✨ สั่งสร้างวิดีโอด้วย AI", type="primary"):
            with st.spinner("⏳ AI กำลังประมวลผลและอบวิดีโอให้คุณอยู่ กรุณารอสักครู่..."):
                try:
                    # 1. ส่งคำขอสร้างวิดีโอ (Generation)
                    generation_url = "https://api.stability.ai/v2beta/image-to-video"
                    headers = {"authorization": f"Bearer {api_key}"}
                    files = {"image": uploaded_file.getvalue()}
                    data = {
                        "seed": 0,
                        "cfg_scale": 1.8,
                        "motion_bucket_id": motion_bucket_id
                    }
                    
                    response = requests.post(generation_url, headers=headers, files=files, data=data)
                    
                    if response.status_code == 200:
                        generation_id = response.json().get("id")
                        
                        # 2. ตรวจสอบสถานะการสร้าง (Polling ผลลัพธ์)
                        result_url = f"https://api.stability.ai/v2beta/image-to-video/result/{generation_id}"
                        
                        while True:
                            result_response = requests.get(result_url, headers=headers)
                            if result_response.status_code == 202:
                                time.sleep(10)  # กำลังทำอยู่ รออีก 10 วินาที
                            elif result_response.status_code == 200:
                                # สร้างเสร็จแล้ว!
                                video_bytes = result_response.content
                                st.success("🎉 สร้างวิดีโอสำเร็จแล้ว!")
                                st.video(video_bytes)
                                break
                            else:
                                st.error(f"❌ เกิดข้อผิดพลาดขณะดึงผลลัพธ์: {result_response.text}")
                                break
                    else:
                        st.error(f"❌ ส่งรูปไปหา AI ไม่สำเร็จ: {response.text}")
                except Exception as e:
                    st.error(f"❌ เกิดปัญหาการเชื่อมต่อ: {str(e)}")
