from __future__ import annotations
import cv2
import helpers
import dearpygui.dearpygui as dpg
import config
import time
import math
vid="vid3.mp4"
width=640
height=480
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
#cap = cv2.VideoCapture(vid)
#width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
#height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
print(width)
print(height)

class contact():
    targets=[]
    def __init__(self,x:int,y:int,track_time:float,max_track_history:int=5,track_history:list[contact]=[]):
        self.x:int=x
        self.y:int=y
        self.max_track_history:int=max_track_history
        self.track_history:list=track_history
        self.track_time:float=track_time
        self.maximum_timeout:int=120         # maximum frames before contact gets deleted used in tandem with self.updated
        self.updated:bool=False               # used during Target position updating in def "update_targets"

        if not track_history: # no track_history data
            self.angle_of_momentum=0
            self.velocity_x=0
            self.velocity_y=0
            self.velocity=0

        else:
            last_ping=track_history[-1]
            self.angle_of_momentum_radians=math.atan2(y-last_ping.last_y,x-last_ping.last_x) % (2 * math.pi)
            self.angle_of_momentum_degrees = math.degrees(self.angle_of_momentum_radians)
            self.velocity_x=(self.x-last_ping.x)
            self.velocity_y=(self.y-last_ping.y)
            self.velocity=((self.velocity_x ** 2)+(self.velocity_y ** 2)) ** 0.5


        
"""
    @staticmethod
    def update_targets(targets_this_frame:list[contact]):
        if len(contact.targets)==0:
            for target in targets_this_frame:
                contact.targets.append(target)
            return
        
        old_targets_frame:list[contact]=contact.targets
        for unregistered_target in targets_this_frame:
            possible_candidates:list[contact]=[]
            for i,old_target in enumerate(old_targets_frame):

                # old frame had a Target with no history and is within the "minimum_start_gate_size" 
                if not old_target.track_history: 
                    if (abs(unregistered_target.x - old_target.x) < config.minimum_start_gate_size) and (abs(unregistered_target.y - old_target.y) < config.minimum_start_gate_size):
                        possible_candidates.append([old_targets_frame[i],i])
                        continue

                print(f"old_target.track_history{old_target.track_history}")
                # old frame had a Target with history and the predicted position is within the "prediction_leniency" 
                delta_time=unregistered_target.track_time-old_target.track_time
                predicted_position_x=old_target.x+((old_target.velocity * delta_time) * math.cos(old_target.angle_of_momentum_radians))
                predicted_position_y=old_target.y+((old_target.velocity * delta_time) * math.cos(old_target.angle_of_momentum_radians))
                if (abs(unregistered_target.x - predicted_position_x) < config.prediction_leniency) and (abs(unregistered_target.y - predicted_position_y) < config.prediction_leniency):
                    possible_candidates.append([old_targets_frame[i],i])
                    continue

        
            #TODO: determine best combination of unregistered targets to possible_candidates targets based off distance 
            
        contact.targets=targets_this_frame
"""



        


            
            


        





helpers.init_GUI(width,height)








_,temp_frame=cap.read()
temp_frame=cv2.cvtColor(temp_frame, cv2.COLOR_BGR2GRAY)
_,old_frame = cv2.threshold(temp_frame, config.sensitivity, 255, cv2.THRESH_BINARY)

while dpg.is_dearpygui_running():
    frame_time=time.perf_counter()
    got_cap,color_frame = cap.read()
    if not got_cap:
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        #cap = cv2.VideoCapture(vid)
        print("reset")
        continue
    
    new_frame = cv2.cvtColor(color_frame, cv2.COLOR_BGR2GRAY)
            
    _,thresh_diff_frame = cv2.threshold(cv2.absdiff(new_frame, old_frame), config.sensitivity, 255, cv2.THRESH_BINARY)
    
    old_frame=new_frame
    # Find separate clusters
    contours, _=cv2.findContours(thresh_diff_frame,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)

    thresh_diff_frame=cv2.cvtColor(thresh_diff_frame, cv2.COLOR_GRAY2BGR)


    targets_this_frame:list[contact,contact]=[]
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
        #targets_this_frame.append(contact(cx,cy,frame_time))
        # Calculate square corners
        x1 = cx - side // 2
        y1 = cy - side // 2
        x2 = x1 + side
        y2 = y1 + side
        cv2.circle(thresh_diff_frame, (cx, cy), 4, (0, 0, 255), -1)
        cv2.rectangle(thresh_diff_frame,(x1, y1),(x2, y2),(0, 255, 0),2)
    #contact.update_targets(targets_this_frame)
        

    dpg.set_value("output_texture", helpers.convert_for_dpg(thresh_diff_frame))
    dpg.render_dearpygui_frame()

dpg.destroy_context()