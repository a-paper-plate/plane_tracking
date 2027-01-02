from __future__ import annotations
import helpers
import config
import math
import cv2









class contact():
    targets=[]
    selected_contact:contact|None=None
    detected_targets:int=0
    def __init__(self,frame_number:float,x:int,y:int,b_box_size:int,max_track_history:int=5,track_history:list[contact]=[],history_required_to_display:int=1):
        contact.detected_targets+=1
        self.id = contact.detected_targets
        self.x:int = x
        self.y:int = y
        
        self.max_track_history:int = max_track_history
        self.track_history:list = [] 
        self.track_history_xy:list[int,int]=[]

        # used for rendering
        self.history_required_to_display:int = history_required_to_display
        self.selected:bool=False
        self.display:bool=False
        self.b_box_size = b_box_size
        self.b_box = ((self.x - (b_box_size // 2),self.y - (b_box_size // 2)),(self.x + (b_box_size // 2),self.y + (b_box_size // 2)))


        #used for determining the candidates in the next frame in which this object could be
        self.maximum_timeout:int = 10      # maximum frames before contact gets deleted used in tandem with self.updated
        self.updated:bool = False           # used during Target position updating in def "update_targets"
        self.candidates:list[list[contact,int]]=[]
        self.frame_number:float = frame_number  # when this contact was seen
        self.predicted_position_y=self.y
        self.predicted_position_x=self.x
        self.history_determined=False
        

        if not self.track_history: # no track_history data
            
            self.angle_of_momentum_radians:float|None = 0
            self.angle_of_momentum_degrees:float|None = 0
            self.velocity_x:int|None = None
            self.velocity_y:int|None = None
            self.velocity:int|None = None
            self.predicted_position_x:int|None = None
            self.predicted_position_y:int|None = None

        else:
            
            last_ping=track_history[-1]
            self.angle_of_momentum_radians:float|None = math.atan2(y-last_ping.y,x-last_ping.x)+math.pi % (2 * math.pi)
            self.angle_of_momentum_degrees:float|None = math.degrees(self.angle_of_momentum_radians)
            self.velocity_x:int|None = (self.x-last_ping.x)
            self.velocity_y:int|None = (self.y-last_ping.y)
            self.velocity:int|None = ((self.velocity_x ** 2)+(self.velocity_y ** 2)) ** 0.5
            self.predicted_position_x:int|None = None
            self.predicted_position_y:int|None = None



    
    def update_pos_estimation(self,current_time:float)->None:
        """updates predicted_position_x/y of caller based off historic x/y and the inputted time difference\n
        (position extrapolation)
        """
        frame_delta=helpers.get_frame_delta(self.frame_number,current_time)
        self.predicted_position_x=self.x+((self.velocity * frame_delta) * math.cos(self.angle_of_momentum_radians))
        self.predicted_position_y=self.y+((self.velocity * frame_delta) * math.sin(self.angle_of_momentum_radians))



    
    @staticmethod
    def render_contacts(CV2_texture):
        for target in contact.targets:
            if target.display:
                
                if not target.selected:
                    cv2.line(CV2_texture,target.b_box[0],target.b_box[1],config.not_selected_contact_color,1)
                    cv2.line(CV2_texture,(target.b_box[0][0]+target.b_box_size,target.b_box[0][1]),(target.b_box[1][0]-target.b_box_size,target.b_box[1][1]),config.not_selected_contact_color,1)
                    cv2.rectangle(CV2_texture,target.b_box[0],target.b_box[1],config.not_selected_contact_color,2)
                    continue
                cv2.line(CV2_texture,target.b_box[0],target.b_box[1],config.selected_contact_color,1)
                cv2.line(CV2_texture,(target.b_box[0][0]+target.b_box_size,target.b_box[0][1]),(target.b_box[1][0]-target.b_box_size,target.b_box[1][1]),config.selected_contact_color,1)
                cv2.rectangle(CV2_texture,target.b_box[0],target.b_box[1],config.selected_contact_color,2)
                if len(target.track_history)>=1:
                    if config.use_frame_delta_for_Arrow:
                        prediction_arrow_length=helpers.get_frame_delta(target.track_history[0].frame_number,target.frame_number)
                    else:
                        prediction_arrow_length=config.prediction_arrow_length_slider
                    prediction_arrow_end_x=int(target.x+(prediction_arrow_length * math.cos(target.angle_of_momentum_radians)))
                    prediction_arrow_end_y=int(target.y+(prediction_arrow_length * math.sin(target.angle_of_momentum_radians)))
                    cv2.arrowedLine(CV2_texture,(target.x, target.y),(prediction_arrow_end_x,prediction_arrow_end_y),(94, 16, 148),thickness=10,tipLength=0.2)
                    last_xy=(target.x,target.y)
                    if config.show_history:
                        for new_xy in target.track_history_xy:
                            cv2.line(CV2_texture,new_xy,last_xy,(43, 39, 227),3)
                            last_xy=new_xy


    
    @staticmethod
    def _update_target(target:contact, target_to_update_with:contact|None=None):
        target.updated=True
        # no new Target, maximum_timeout reduced and there added to contact.targets to be used next frame unless they timeout
        if target_to_update_with==None:
            target.maximum_timeout-=1
            if target.maximum_timeout > 0:
                target.candidates=[]
                contact.targets.append(target)
            return
            
            
            

        
        if target_to_update_with.selected:
            target.selected=True
            contact.selected_contact=target
        
        
        
        target.angle_of_momentum_radians = math.atan2(target_to_update_with.y-target.y,target_to_update_with.x-target.x)+math.pi % (2 * math.pi)
        target.angle_of_momentum_degrees = math.degrees(target.angle_of_momentum_radians)
        target.velocity_x = (target.x-target_to_update_with.x)
        target.velocity_y = (target.y-target_to_update_with.y)
        target.velocity = ((target.velocity_x ** 2)+(target.velocity_y ** 2)) ** 0.5
        target.track_history=target_to_update_with.track_history
        target.track_history.insert(0,target_to_update_with)
        target.track_history_xy=target_to_update_with.track_history_xy
        target.track_history_xy.insert(0,(target_to_update_with.x,target_to_update_with.y))
        target.id=target_to_update_with.id
        if len(target.track_history)>target.max_track_history:
            target.track_history.pop()
        target_to_update_with.updated=True
        if len(target.track_history)>=target.history_required_to_display:
            target.display=True
        contact.targets.append(target)



    
    @staticmethod
    def _determine_best_candidate(old_targets):
        for old_target in old_targets:
                    
            #any old targets that do not have a viable contact gets maximum_timeout updated and removed if necessary
            if not old_target.candidates:
                contact._update_target(old_target)
                continue
            
            

            # both the old Target and the candidate for old Target only have each other as an option
            if (len(old_target.candidates)==1) and (len(old_target.candidates[0][0].candidates)==1):
                contact._update_target(old_target.candidates[0][0],old_target)
                continue


            
            old_target.candidates.sort(key=lambda x: x[1])
            for temp in old_target.candidates:
                candidate:contact=temp[0]
                distance_from_predicted_position:float=temp[1]
                if candidate.history_determined:
                    continue

                best_old_target_from_candidate=candidate.candidates[0]
                for opposing_old_target_and_distance in candidate.candidates:
                    if not (opposing_old_target_and_distance[0].history_determined)and(opposing_old_target_and_distance[1]<best_old_target_from_candidate[1]):
                        best_old_target_from_candidate=opposing_old_target_and_distance
                if best_old_target_from_candidate[0]==old_target:
                    contact._update_target(candidate,old_target)
                    break


            if not old_target.updated:
                contact._update_target(old_target)
        for old_target in old_targets:
            old_target.updated=False




    
    @staticmethod
    def update_targets(targets_this_frame:list[contact]):
        # there are 0 old targets which means all targets from this Frame are new targets
        if len(contact.targets)==0:
            contact.targets=targets_this_frame
            return
        old_targets=contact.targets
        contact.targets=[]

        for unregistered_target in targets_this_frame:
            for old_target in old_targets:
                
                difference_in_position=helpers.get_difference_in_pos((unregistered_target.x,unregistered_target.y),(old_target.x,old_target.y))
                
                if not old_target.track_history: 

                    # old frame had a Target with no history and is within the "minimum_start_gate_size" 
                    if (difference_in_position < config.minimum_start_gate_size) and (difference_in_position < config.minimum_start_gate_size):
                        old_target.candidates.append([unregistered_target,difference_in_position])
                        unregistered_target.candidates.append([old_target,difference_in_position])
                    continue

                # old frame had a Target with history and the predicted position is within the "prediction_leniency" 
                old_target.update_pos_estimation(unregistered_target.frame_number)
                if (abs(unregistered_target.x - old_target.predicted_position_x) < config.prediction_leniency) and (abs(unregistered_target.y - old_target.predicted_position_y) < config.prediction_leniency):
                    old_target.candidates.append([unregistered_target,difference_in_position])
                    unregistered_target.candidates.append([old_target,difference_in_position])
                    continue
                

        contact._determine_best_candidate(old_targets)
        for target in targets_this_frame:
            target.candidates=[]
        contact.targets.extend(targets_this_frame)


    
    @staticmethod
    def update_selected(x,y):
        best_choice=[contact.targets[0],abs(contact.targets[0].x-x)+abs(contact.targets[0].y-y)]
        for target in contact.targets:
            target.selected=False
            if target.display:
                distance_away=abs(target.x-x)+abs(target.y-y)
                if distance_away<best_choice[1]:
                    print(f"distance away:{distance_away}")
                    best_choice=[target,distance_away]
        print(f"contact x:{best_choice[0].x}")
        print(f"contact y:{best_choice[0].y}")
        
        best_choice[0].selected=True
        contact.selected_contact=best_choice[0]