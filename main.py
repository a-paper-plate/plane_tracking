import cv2
import helpers
import dearpygui.dearpygui as dpg
import config
from contact import *

width=640
height=480
#cap = cv2.VideoCapture(0)
#cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
#cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
cap = cv2.VideoCapture(config.vid)
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
print(width)
print(height)


helpers.init_GUI(width,height)


_,temp_frame=cap.read()
temp_frame=cv2.cvtColor(temp_frame, cv2.COLOR_BGR2GRAY)
_,old_frame = cv2.threshold(temp_frame, config.sensitivity, 255, cv2.THRESH_BINARY)

frame_number=0
while dpg.is_dearpygui_running():
    
    
    got_cap,color_frame = cap.read()
    if (not got_cap) or (config.update_video_capture):
        if config.use_camera:
            cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        cap = cv2.VideoCapture(config.vid)
        config.update_video_capture=False
        _,temp_frame=cap.read()
        temp_frame=cv2.cvtColor(temp_frame, cv2.COLOR_BGR2GRAY)
        _,old_frame = cv2.threshold(temp_frame, config.sensitivity, 255, cv2.THRESH_BINARY)
        frame_number=0
        continue


    frame_number+=1
    new_frame = cv2.cvtColor(color_frame, cv2.COLOR_BGR2GRAY)
            
    _,thresh_diff_frame = cv2.threshold(cv2.absdiff(new_frame, old_frame), config.sensitivity, 255, cv2.THRESH_BINARY)
    
    old_frame=new_frame
    
    # Find separate clusters
    contours, _=cv2.findContours(thresh_diff_frame,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)


    targets_this_frame:list[contact]=[]
    
    for contour in contours:
        if cv2.contourArea(contour) < config.minimum_size:
            continue
        # Square outline
        x, y, w, h = cv2.boundingRect(contour)
        # Make it a square
        side = max(w, h)
        
        # Find center
        cx = x + w // 2
        cy = y + h // 2
        
        targets_this_frame.append(contact(frame_number=frame_number,x=cx,y=cy,b_box_size=side))
    
    
    contact.update_targets(targets_this_frame)
    helpers.update_selected_target_window(color_frame)
    output_frame=helpers.combine_render_options(width,height,color_frame,thresh_diff_frame)
    
    dpg.set_value("output_texture", helpers.convert_for_dpg(output_frame))
    helpers.old_frame_time=helpers.new_frame_time
    dpg.render_dearpygui_frame()
    
    

dpg.destroy_context()