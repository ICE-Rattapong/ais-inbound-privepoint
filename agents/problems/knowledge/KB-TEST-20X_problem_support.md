# วิธีแก้ปัญหา AIS Points เบื้องต้น (ข้อมูลทดสอบ) / AIS Points problem support (test data)

> TEST DATA ONLY for problem flows 202, 203, 205 and 209. Not real iKM content.
> ข้อมูลทดสอบสำหรับ flow ปัญหา 202, 203, 205 และ 209 เท่านั้น ยังไม่ใช่ข้อมูลจริงจาก iKM

## เช็คพอยท์ผ่าน USSD ไม่ได้ / Cannot check points balance by USSD
- TH: กด *550*2# แล้วกดโทรออก รอรับ SMS แจ้งพอยท์คงเหลือ หรือเช็คพอยท์บนแอป myAIS หน้า เมนูสิทธิพิเศษ (Privileges)
- EN: Dial *550*2# and press call, then wait for the SMS with your points balance. You can also check points on the myAIS app, Privileges page.
- Privilege Menu myAIS Deeplink (STG): https://mws-stg.adldigitalservice.com/openWebToApp?URI=myais://Privileges

## แลกสิทธิพิเศษไม่ได้ / Cannot redeem a campaign
- TH: เปิดแอป myAIS > AIS Points > เลือกสิทธิพิเศษ > ตรวจสอบว่าพอยท์พอและแคมเปญยังเปิดอยู่ > กดแลก
- EN: Open the myAIS app > AIS Points > choose the privilege > check you have enough points and the campaign is still open > Redeem.
- Privilege Menu myAIS Deeplink (STG): https://mws-stg.adldigitalservice.com/openWebToApp?URI=myais://Privileges

## หาโค้ดหลังแลกไม่เจอ / Cannot find the code after redeeming
- TH: เปิดแอป myAIS > หน้า ประวัติพอยท์ (Loyalty History) > เลือกรายการที่แลก เพื่อดูโค้ดอีกครั้ง
- EN: Open the myAIS app > Loyalty History page > choose the redeemed item to see the code again.
- Loyalty History myAIS Deeplink (STG): https://mws-stg.adldigitalservice.com/openWebToApp?URI=myais://transferpoint?tab=history

## ปัญหาการจัดส่งของพรีเมียม / Premium delivery problem
- TH: จัดส่งภายใน 14 วันทำการหลังแลก ตรวจสอบสถานะได้จากเลขพัสดุ (tracking number) ใน SMS
- EN: Delivered within 14 working days after redeeming; check the status with the tracking number in the SMS.
