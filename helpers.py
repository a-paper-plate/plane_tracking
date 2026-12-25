import time
import cv2 
import numpy as np
import dearpygui.dearpygui as dpg
import config


    



def change_visibility(sender,_,obj):
  visibility=not dpg.get_item_user_data(obj)
  dpg.configure_item(obj,show=visibility,user_data=bool(visibility))
  dpg.configure_item(f"{obj}_close",show=bool(visibility))
  dpg.configure_item(f"{obj}_open",show=bool(not visibility))


def  init_texture_registry(height,width):
    with dpg.texture_registry():
        initial_frame = np.zeros((height, width, 4), dtype=np.float32)
        initial_frame[:, :, 3] = 0.0
        dpg.add_raw_texture(
                width=width,
                height=height,
                default_value=initial_frame.ravel(),
                format=dpg.mvFormat_Float_rgba,
                tag="camera_texture"
                )
        dpg.add_raw_texture(
                width=width,
                height=height,
                default_value=initial_frame.ravel(),
                format=dpg.mvFormat_Float_rgba,
                tag="output_texture"
                )



def init_GUI(width,height):
    dpg.create_context()
    dpg.create_viewport(title='test', width=800, height=600)
    dpg.setup_dearpygui()
    dpg.show_viewport()
    #dpg.show_item_registry()
    #dpg.show_debug()
    #dpg.show_metrics()
    
    
    init_texture_registry(height,width)
    with dpg.window(label="Example Window",tag="Primary_Window"):
        with dpg.group(horizontal=True):
            with dpg.child_window(width=160, border=True,tag="side_window",user_data=True,resizable_x=True):
                with dpg.table(header_row=False, borders_innerH=False, borders_outerH=False,borders_innerV=False, borders_outerV=False):
                    # Column 1: close button
                    dpg.add_table_column(width_fixed=True)
                    # Column 2: works with column 4 to Center the title
                    dpg.add_table_column(width_stretch=True)
                    # Column 3: title
                    dpg.add_table_column(width_fixed=True)
                    # Column 4: works with column 2 to Center the title
                    dpg.add_table_column(width_stretch=True)
                    with dpg.table_row():
                        dpg.add_button(label="X",tag="side_window_close",user_data="side_window", callback=change_visibility)
                        dpg.add_spacer()
                        dpg.add_text("settings")
                        dpg.add_spacer()
                dpg.add_separator()
                dpg.add_slider_int(label="sensitivity",callback=lambda sender:vars(config).update({"sensitivity":dpg.get_value(sender)}),max_value=100,default_value=config.sensitivity)
                dpg.add_slider_int(label="minimum size",callback=lambda sender:vars(config).update({"minimum_size":dpg.get_value(sender)}),max_value=600,default_value=config.minimum_size)
                dpg.add_slider_int(label="minimum gate size",callback=lambda sender:vars(config).update({"minimum_start_gate_size":dpg.get_value(sender)}),max_value=255,default_value=config.minimum_start_gate_size)
                dpg.add_slider_int(label="minimum gate size",callback=lambda sender:vars(config).update({"prediction_leniency":dpg.get_value(sender)}),max_value=500,default_value=config.prediction_leniency)
                dpg.add_slider_int(label="prediction arrow length",callback=lambda sender:vars(config).update({"prediction_arrow_length":dpg.get_value(sender)}),max_value=200,default_value=config.prediction_leniency)
                                

            with dpg.child_window(width=-1, border=False,tag="image_window"):
                with dpg.group(horizontal=True):
                    with dpg.child_window(width=30, border=True,tag="side_window_open",show=False): #the tag is inverted because it is the action in which it does not what it is
                        dpg.add_button(label="O",tag="side_window_open_button",user_data="side_window", callback=change_visibility)
                    dpg.add_image(texture_tag="output_texture")

    dpg.set_primary_window("Primary_Window", True)
    




def convert_for_dpg(image):
  # Convert BGR to RGBA
  image_dpg=cv2.cvtColor(image, cv2.COLOR_BGR2RGBA)
  # Convert uint8 [0, 255] to float32 [0, 1]
  image_dpg = image_dpg.astype(np.float32) / 255.0
  image_dpg.flatten()
  return image_dpg


def timeFunc(func: callable):
        """times the function that this is tagged to\n example: \n@timeFunc\ndef foo():"""
        def wrap(*args, **kwagrs):
            startT: int = time.time()
            result = func(*args, **kwagrs)
            endT: int = time.time()
            
            print(f"{func.__name__} completed in {endT - startT}s or {round(1000/round((endT - startT)*1000))}fps")
            return result
        return wrap

def get_difference_in_pos(coordinate_1:tuple[int,int],coordinate_2:tuple[int,int])->float:
    return ((coordinate_1[0] - coordinate_2[0])**2+(coordinate_1[1] - coordinate_2[1])**2)**0.5