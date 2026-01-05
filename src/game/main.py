import pygame
from pygame import colordict
import random
import numpy as np
import cv2
from itertools import product
from numba import njit
import os
import matplotlib.colors as mcolors
import colornames 
from collections import Counter
from pathlib import Path







import sys
resources_path = (Path(__file__).parent / '../../resources').resolve()
src_path = (Path(__file__).parent / '..').resolve()
sys.path.insert(0, str(resources_path))   # ensure all paths access are same as original
sys.path.insert(0, str(src_path))  # add src to path for other module imports
os.chdir(resources_path)  # ensure working directory are same as original

















# Initialize pygame
pygame.init()

kills =0

boss_here = False
LVL = 0             
print('SILAS.INC//UFG3OSv3.0.4R')
print('5th version of the Untitled Fighting Game 3 series')
print('54th version of the Untitled Fighting Game Series')
# Screen setup
SCREEN_WIDTH, SCREEN_HEIGHT = 950,750
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
#distance = 0
distance =0
index = 0
stage = index + 1
waiting = False
pygame.display.set_caption("Untitled Fighting Game 3.0.4")
background_img_list = []
background_img_list.extend([pygame.image.load(f'background_images/background{i}.jpg') for i in range(1,5)])
background_img_list.extend([pygame.image.load(f'background_images/background{i}.WebP') for i in range(5,21)])
background_img_list.extend([pygame.image.load(f'background_images/background21.WebP')])
draw = True
mission_complete_ending_cutscene = [pygame.image.load(f'cutscenes/mission_complete_ending/mission_complete_ending1.png')]
background_img_x = 0

# Colors and timing
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
clock = pygame.time.Clock()
FPS = 60

player_original_health = 2000
# Global variables
player_health = player_original_health
spawn_timer = 0
march_timer = 0
score = 0
weapon_ID = 1  # Initialize weapon ID



def get_files_from_all_subfolders(main_folder):
    """Get files from all direct subfolders (1 level deep)"""
    main_path = Path(main_folder)
    all_files = []
    
    # Get all direct subdirectories
    for subfolder in main_path.iterdir():
        if subfolder.is_dir():
            for file_path in subfolder.iterdir():
                if file_path.is_file():
                    all_files.append(str(file_path))
    
    return all_files

all_images_paths = []
gun_paths = []
all_images = []
all_images_paths.extend(get_files_from_all_subfolders(f'enemy images'))
all_images_paths.extend(get_files_from_all_subfolders(f'item_images'))
all_images_paths.extend(get_files_from_all_subfolders(f'knife_slash'))
all_images_paths.extend(get_files_from_all_subfolders(f'melee_weapons'))
all_images_paths.extend(get_files_from_all_subfolders(f'pet_images'))
all_images_paths.extend(get_files_from_all_subfolders(f'projectile_images'))
all_images_paths.extend(get_files_from_all_subfolders(f'special_skins'))
all_images_paths.extend(get_files_from_all_subfolders(f'tnt_images'))
all_images_paths.extend(get_files_from_all_subfolders(f'gun_images'))

for path in all_images_paths:
    
    all_images.append(pygame.image.load(path).convert_alpha())
    
    

    






def tint_image(image: pygame.Surface, hue_shift: float) -> pygame.Surface:
    """Returns a new Surface with hue shifted by hue_shift (0–360 degrees)."""
    image = image.convert_alpha()

    arr = pygame.surfarray.pixels3d(image).copy()
    print(arr)
    alpha = pygame.surfarray.pixels_alpha(image).copy()

    arr = arr.astype(np.float32) / 255.0
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]         
    maxc = np.max(arr, axis=-1)
    minc = np.min(arr, axis=-1)
    v = maxc
    s = np.where(maxc == 0, 0, (maxc - minc) / maxc)

    h = np.zeros_like(maxc)
    mask = maxc == minc
    h[~mask & (maxc == r)] = (g - b)[~mask & (maxc == r)] / (maxc - minc)[~mask & (maxc == r)]
    h[~mask & (maxc == g)] = 2.0 + (b - r)[~mask & (maxc == g)] / (maxc - minc)[~mask & (maxc == g)]
    h[~mask & (maxc == b)] = 4.0 + (r - g)[~mask & (maxc == b)] / (maxc - minc)[~mask & (maxc == b)]
    h = (h / 6.0) % 1.0

    h = (h + hue_shift / 360.0) % 1.0

    i = (h * 6.0).astype(int)
    f = (h * 6.0) - i
    p = v * (1 - s)
    q = v * (1 - f * s)
    t = v * (1 - (1 - f) * s)

    i = i % 6
    r_new = np.choose(i, [v, q, p, p, t, v])
    g_new = np.choose(i, [t, v, v, q, p, p])
    b_new = np.choose(i, [p, p, t, v, v, q])

    rgb = np.stack([r_new, g_new, b_new], axis=-1)
    rgb = (rgb * 255).astype(np.uint8)

    new_surf = pygame.Surface(image.get_size(), flags=pygame.SRCALPHA)
    pygame.surfarray.blit_array(new_surf, rgb)
    new_surf.lock()
    pygame.surfarray.pixels_alpha(new_surf)[:] = alpha
    new_surf.unlock()
    return new_surf


@njit
def darken_array(arr, amount):
    return np.clip(arr * (1 - amount), 0, 255).astype(np.uint8)

@njit
def lighten_array(arr, amount):
    return np.clip(arr + (255 - arr) * amount, 0, 255).astype(np.uint8)



def darken_image(image, amount):
    rgb = pygame.surfarray.pixels3d(image).copy()
    alpha = pygame.surfarray.pixels_alpha(image).copy()

    darkened = np.clip(rgb * (1 - amount), 0, 255).astype(np.uint8)

    surface = pygame.Surface(image.get_size(), flags=pygame.SRCALPHA)
    pygame.surfarray.blit_array(surface, darkened)
    pygame.surfarray.pixels_alpha(surface)[:] = alpha
    return surface

def lighten_image(image, amount):
    rgb = pygame.surfarray.pixels3d(image).copy()
    alpha = pygame.surfarray.pixels_alpha(image).copy()

    lightened = np.clip(rgb + (255 - rgb) * amount, 0, 255).astype(np.uint8)

    surface = pygame.Surface(image.get_size(), flags=pygame.SRCALPHA)
    pygame.surfarray.blit_array(surface, lightened)
    pygame.surfarray.pixels_alpha(surface)[:] = alpha
    return surface
def adjust_brightness(image, amount):
    rgb = pygame.surfarray.pixels3d(image).copy().astype(np.int16)  # Prevent overflow
    alpha = pygame.surfarray.pixels_alpha(image).copy()

    if amount < 0:
        # Darken: multiply by (1 - abs(amount))
        factor = 1 + amount  # since amount is negative
        rgb = np.clip(rgb * factor, 0, 255)
    else:
        # Lighten: interpolate toward 255
        rgb = np.clip(rgb + (255 - rgb) * amount, 0, 255)

    rgb = rgb.astype(np.uint8)

    surface = pygame.Surface(image.get_size(), flags=pygame.SRCALPHA)
    pygame.surfarray.blit_array(surface, rgb)
    pygame.surfarray.pixels_alpha(surface)[:] = alpha
    return surface


def saturation(image, factor):
    # Convert surface to NumPy array (RGB)
    rgb_array = pygame.surfarray.array3d(image)
    rgb_array = np.transpose(rgb_array, (1, 0, 2))  # Pygame uses (width, height), OpenCV needs (height, width)

    # Convert to HSV
    hsv_array = cv2.cvtColor(rgb_array, cv2.COLOR_RGB2HSV).astype(np.float32)

    # Boost saturation (channel 1)
    hsv_array[:, :, 1] = np.clip(hsv_array[:, :, 1] * factor, 0, 255)

    # Convert back to RGB
    rgb_result = cv2.cvtColor(hsv_array.astype(np.uint8), cv2.COLOR_HSV2RGB)

    # Create new surface
    rgb_result = np.transpose(rgb_result, (1, 0, 2))  # Convert back to (width, height)
    result_surface = pygame.Surface(image.get_size(), pygame.SRCALPHA)
    pygame.surfarray.blit_array(result_surface, rgb_result)

    # Copy alpha channel
    alpha = pygame.surfarray.array_alpha(image)
    pygame.surfarray.pixels_alpha(result_surface)[:, :] = alpha

    return result_surface
bullet_images= [
            pygame.transform.scale(
                pygame.image.load(f'projectile_images/projectile{i}.WebP').convert_alpha(), (30, 30)
            )
            for i in range(1, 200)  # Update this range to match your actual number of bullet images
        ]


gunpack4 = bullet_images

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        
        self.flipped = False
        stickman = pygame.image.load('player_images/skin1.png').convert_alpha()
        
        self.image = pygame.transform.flip(pygame.transform.scale(stickman, (100, 100)),False,False)
        self.image_list = []
        self.image_list.append(self.image)
        self.attack_list = [1]
        self.weapon_classes = ['long_ranged','close_ranged','inventory']
        self.weapon_class = self.weapon_classes[0]
        self.materials_list = []
        self.materials_images_list = []
        
      
        
        
        
        
        
        
        self.selected_skin = 0
        self.image = self.image_list[self.selected_skin]
        self.flipped_image = pygame.transform.flip(self.image, True, False)
        
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 7
        self.guns = [
            pygame.transform.scale(
                pygame.image.load(f'gun_images/gun{i}.WebP').convert_alpha(), (50, 50)
            )
            for i in range(1, 37)  # Change to match your actual number of gun images
        ]
        
        self.close_range_weapons = [
            
        ]
        close_range_weapons_path = 'melee_weapons'
        for filename in os.listdir(close_range_weapons_path):
            if filename.lower().endswith('.webp'):
                close_range_weapons_path_full = os.path.join(close_range_weapons_path,filename)
                image = image = pygame.transform.scale(pygame.image.load(close_range_weapons_path_full).convert_alpha(),(50,50))
                self.close_range_weapons.append(image)
        
        
        
        
        
        print(len(self.guns))
        
        self.gunpack1 = []
        colors = [10,20,30,40,50,60,70,80,90,100,110,120,130,140,150,160,170,180,190,200,210,220,230,
                  240,250,260,270,280,290,300,310,320,330,340,350,360]
        for gun in self.guns:
            for c in colors:
                self.gunpack1.append(tint_image(gun,c))
        
        self.gunpack2 = [
            
            
        ]
        gunpack2_path = 'gun_images/gunpack2'
        for filename in os.listdir(gunpack2_path):
                if filename.lower().endswith('.png'):
                    gun2_image_path = os.path.join(gunpack2_path,filename)
                    image = pygame.transform.scale(pygame.image.load(gun2_image_path).convert(),(50,50))
                    self.gunpack2.append(image)
                    
        self.gunpack3 = []
                    
        gunpack3_path = 'gun_images/gunpack3'
        for filename in os.listdir(gunpack3_path):
                if filename.lower().endswith('.png'):
                    gun3_image_path = os.path.join(gunpack3_path,filename)
                    image = pygame.transform.scale(pygame.image.load(gun3_image_path).convert(),(50,50))
                    self.gunpack3.append(image)
                    
        self.gunpack4 = gunpack4
        self.gunpack5 = []
                    
        gunpack5_path = 'gun_images/gunpack5'
        for filename in os.listdir(gunpack5_path):
                if filename.lower().endswith('.png'):
                    gun5_image_path = os.path.join(gunpack5_path,filename)
                    image = pygame.transform.scale(pygame.image.load(gun5_image_path).convert(),(50,50))
                    self.gunpack5.append(image)
                    
        self.gunpack6 = []  
        gunpack6_path = 'gun_images/gunpack6'
        for filename in os.listdir(gunpack6_path):
                if filename.lower().endswith('.webp'):
                    gun6_image_path = os.path.join(gunpack6_path,filename)
                    image = pygame.transform.scale(pygame.image.load(gun6_image_path).convert(),(50,50))
                    self.gunpack6.append(image)
                    
        self.gunpack7 = []
        for gun in self.gunpack6:
            for c in colors:
                self.gunpack7.append(tint_image(gun,c))
                
        
        
                    
       
                    
        for gun in self.gunpack2 and self.gunpack3 and self.gunpack5 :
            gun.set_colorkey((0,0,0))
            
            
            
            
            
            
        
            
        
            
                    
        
                    
        
   
        
        
        self.selected_gun = 0
        self.selected_material_slot = 0
        self.inventory_cooldown = 0
        self.inventory_cooldown_limit = 10
        
        self.gun_cooldown = 0
        self.selected_closeweapon = 0
        self.closeweaponcooldown = 0
        self.selected_attack_list_index = 0
        self.selected_attack = self.attack_list[self.selected_attack_list_index]
        self.gun_cooldown_limit = 10
        self.closeweapon_cooldown_limit = 10
        self.skin_cooldown = 0
        self.skin_cooldown_limit = 5
        self.tint = 0
        self.light_shade = 0
        self.dark_shade = 0
        self.saturation = 1
        self.gun_materials = []
        
        
        
        
        
        
       
        self.skinpack1_alpha = [
            
        
                pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/player_images/skin{i}.png'
                    ).convert_alpha(),(50,70)
                )for i in range(2,266)]
        
        
        
        
       
        
        self.skinpack1 = []
        self.attack_change_cooldown = 0
        self.attack_change_cooldown_limit = 10
        
            
        self.altered_images =[]
        self.knife_materials = []
        
        self.skinpack1.extend(self.skinpack1_alpha)
        self.skinpack2 = [
            pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/special_enemy_t1_images/costume{i}.png'
                    ).convert_alpha(),(50,70)
                )for i in range(2,209)]
        self.skinpack3 = [
            
    
                pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/player_images/costume{i}.png'
                    ).convert_alpha(),(50,50)
                )for i in range(1,79)]
        self.skinpack4= [
                
            
            
        
                pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/hover_images/costume{i}.png'
                    ).convert_alpha(),(50,50)
                )for i in range(1,63)]
        self.skinpack5= [
                
            
            
        
                pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/droid_images/costume{i}.png'
                    ).convert_alpha(),(50,50)
                )for i in range(1,50)]
        self.skinpack6= [
                
            
            
        
                pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/glacier_images/costume{i}.png'
                    ).convert_alpha(),(50,50)
                )for i in range(1,19)]
        self.skinpack7= [
                
            
            
        
                pygame.transform.scale(
                    pygame.image.load(
                        f'special_skins/skinpack7/costume{i}.png'
                    ).convert_alpha(),(50,50)
                )for i in range(1,29)]
        self.skinpack8= [
                
            
            
        
                pygame.transform.scale(
                    pygame.image.load(
                        f'special_skins/skinpack8/costume{i}.png'
                    ).convert_alpha(),(50,50)
                )for i in range(1,9)]
        self.skinpack9= [
                
            
            
        
                pygame.transform.scale(
                    pygame.image.load(
                        f'special_skins/skinpack9/costume{i}.png'
                    ).convert_alpha(),(50,50)
                )for i in range(1,28)]
        
        
        
                
                    
                    
        
        

    def change_gun(self):
        if self.gun_cooldown == 0:
            self.selected_gun = (self.selected_gun + 1) % len(self.guns)
            self.gun_cooldown = self.gun_cooldown_limit
            
    def change_knife(self):
        if self.closeweaponcooldown == 0:
            self.selected_closeweapon = (self.selected_closeweapon +1)%len(self.close_range_weapons)
            self.closeweaponcooldown = self.closeweapon_cooldown_limit
            
    def change_inventory_slot(self):
        if len(self.materials_images_list) > 0:
            if self.inventory_cooldown == 0:
                self.selected_material_slot = (self.selected_material_slot + 1) % len(self.materials_images_list)
                self.inventory_cooldown = self.inventory_cooldown_limit
        else:
            self.selected_material_slot = 0  # Reset to avoid invalid index
            
    
    def change_attack(self):
        
        if self.attack_change_cooldown == 0:
            self.selected_attack_list_index = (self.selected_attack_list_index + 1) % len(self.attack_list)
            self.selected_attack = self.attack_list[self.selected_attack_list_index]
            self.attack_change_cooldown = self.attack_change_cooldown_limit
    


    def change_skin(self):
        if self.attack_change_cooldown == 0:
            self.selected_attack = (self.selected_gun + 1) % len(self.guns)
            self.gun_cooldown = self.attack_change_cooldown_limit
      
    
        if self.skin_cooldown == 0:                
            self.selected_skin = (self.selected_skin + 1) % len(self.image_list)
            self.tint = 0
            self.light_shade = 0
            self.image = self.image_list[self.selected_skin]
            self.flipped_image = pygame.transform.flip(self.image, True, False)
            self.skin_cooldown = self.skin_cooldown_limit

    def update_cooldown(self):
        if self.gun_cooldown > 0:
            self.gun_cooldown -= 1
        if self.skin_cooldown > 0:
            self.skin_cooldown -= 1
        if self.attack_change_cooldown >0:
            self.attack_change_cooldown -= 1
        if self.closeweaponcooldown > 0:
            self.closeweaponcooldown -= 1
        if self.inventory_cooldown > 0:
            self.inventory_cooldown -= 1

        
        
    def change_tint(self):
        if self.image != self.image_list[0] or self.image not in self.skinpack7:
            self.tint += 1
            if self.tint > 360:
                self.tint = 0
        else:
            self.tint = 0
    def brighten_shade(self):
        if self.image != self.image_list[0] or self.image not in self.skinpack7:
            
            self.light_shade += 0.01
    
        if self.light_shade >= 1:
            self.light_shade = 0
    def darken_shade(self):
        if self.image != self.image_list[0] or self.image not in self.skinpack7:
            
            self.light_shade -= 0.01
        if self.light_shade <= -1:
            self.light_shade = 0
    def higher_saturation(self):
        if self.image != self.image_list[0] or self.image not in self.skinpack7:
            self.saturation += 0.1
        if self.saturation > 25:
            self.saturation = 1
    def lower_saturation(self):
        if self.image != self.image_list[0] or self.image not in self.skinpack7:
            self.saturation -= 0.1
        if self.saturation < 1:
            self.saturation = 1
    def change_long_ranged(self):
        if self.weapon_class != self.weapon_classes[0]:
            
            self.weapon_class = self.weapon_classes[0]
    def change_close_ranged(self):
        if self.weapon_class != self.weapon_classes[1]:
            self.weapon_class = self.weapon_classes[1]
            
    def change_inventory(self):
        if self.weapon_class != self.weapon_classes[2]:
            self.weapon_class = self.weapon_classes[2]
            
    def craft(self):
        if not self.materials_list:
            return
        
        # Initialize material tracking lists if they don't exist
        if not hasattr(self, 'gun_materials'):
            self.gun_materials = [[] for _ in self.guns]
            self.knife_materials = [[] for _ in self.close_range_weapons]
        
        # Ensure material lists match current weapon counts
        gun_count = len(self.guns)
        knife_count = len(self.close_range_weapons)
        
        # Extend material lists if needed
        if len(self.gun_materials) < gun_count:
            self.gun_materials.extend([[] for _ in range(gun_count - len(self.gun_materials))])
        if len(self.knife_materials) < knife_count:
            self.knife_materials.extend([[] for _ in range(knife_count - len(self.knife_materials))])
        
        # Get material to use
        using_material = self.materials_list[self.selected_material_slot]
        
        # Generate random visual properties
        color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
        shade = random.uniform(-0.99, 0.99)
        tint = random.uniform(1.00, 360.00)
        
        # Cache font creation (move to class initialization if possible)
        if not hasattr(self, '_craft_font'):
            self._craft_font = pygame.font.SysFont('Arial', 7)
        font = self._craft_font
        padding = 10
        
        # Cache original weapon images to avoid repeated copying
        if not hasattr(self, '_original_guns'):
            self._original_guns = [gun.copy() for gun in self.guns]
        if not hasattr(self, '_original_knives'):
            self._original_knives = [knife.copy() for knife in self.close_range_weapons]
        
        # Process guns with caching
        new_guns = []
        for i, original_gun in enumerate(self._original_guns):
            # Create modified weapon from cached original
            modified_weapon = tint_image(original_gun.copy(), tint)
            modified_weapon = adjust_brightness(modified_weapon, shade)
            
            # Add material
            self.gun_materials[i].append(using_material)
            
            # Render text
            combined_text = "+".join(self.gun_materials[i])
            text_surface = font.render(combined_text, True, color)
            
            # Position text
            text_y = modified_weapon.get_height() - text_surface.get_height() - padding
            modified_weapon.blit(text_surface, (padding, text_y))
            
            new_guns.append(modified_weapon)
        
        # Process knives with caching
        new_close_range_weapons = []
        for i, original_knife in enumerate(self._original_knives):
            # Create modified knife from cached original
            modified_knife = tint_image(original_knife.copy(), tint)
            modified_knife = adjust_brightness(modified_knife, shade)
            
            # Add material
            self.knife_materials[i].append(using_material)
            
            # Render text
            combined_text = "+".join(self.knife_materials[i])
            text_surface = font.render(combined_text, True, color)
            
            # Position text
            text_y = modified_knife.get_height() - text_surface.get_height() - padding
            modified_knife.blit(text_surface, (padding, text_y))
            
            new_close_range_weapons.append(modified_knife)
        
        # Consume material and update weapons
        self.materials_list.remove(using_material)
        self.guns.extend(new_guns)
        self.close_range_weapons.extend(new_close_range_weapons)  # Fixed the bug here
            
  

    
    def player_input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_RIGHT]:
            self.rect.x += self.speed
            self.flipped = False
    
            
        if keys[pygame.K_LEFT]:
            self.rect.x -= self.speed

            self.flipped = True
        if keys[pygame.K_UP]:
            self.rect.y -= self.speed
        if keys[pygame.K_DOWN]:
            self.rect.y += self.speed
        if keys[pygame.K_1]:
            self.change_gun()
        if keys[pygame.K_3]:
            self.change_skin()
            self.guns
        
            self.image = self.image_list[self.selected_skin]
            self.flipped_image = pygame.transform.flip(self.image,True,False)
        if keys[pygame.K_4]:
            if self.image != self.image_list[0] or self.image not in self.skinpack7:
            
                self.change_tint()
            if self.image == self.image_list[0] or self.image in self.skinpack7:
                self.tint = 0
                
        if keys[pygame.K_5]:
            if self.image != self.image_list[0] or self.image not in self.skinpack7:
                self.brighten_shade()
            if self.image == self.image_list[0] or self.image in self.skinpack7:
                self.light_shade = 0
        if keys[pygame.K_6]:
            if self.image != self.image_list[0] or self.image not in self.skinpack7:
                self.darken_shade()
            if self.image == self.image_list[0] or self.image in self.skinpack7:
                self.light_shade =0
        if keys[pygame.K_7]:
            if self.image != self.image_list[0] or self.image not in self.skinpack7:
                self.higher_saturation()
            if self.image == self.image_list[0] or self.image in self.skinpack7:
                self.saturation =0
        if keys[pygame.K_8]:
            if self.image != self.image_list[0] or self.image not in self.skinpack7:
                self.lower_saturation()
            if self.image == self.image_list[0] or self.image in self.skinpack7:
                self.saturation = 0
        if keys[pygame.K_9]:
            self.change_attack()
        if keys[pygame.K_0]:
            self.change_long_ranged()
        if keys[pygame.K_MINUS]:
            self.change_close_ranged()
        if keys[pygame.K_EQUALS]:
            self.change_knife()
            
        if keys[pygame.K_w]:
            self.change_inventory()
            
        
        if keys[pygame.K_e]:
            if len(self.materials_images_list) == 0:
                pass
            else:
                
                self.change_inventory_slot()
        
        if keys[pygame.K_r]:
            if len(self.materials_images_list) == 0:
                pass
            else:
                self.craft()
                
                
                
                
                
        
            
        
            
        
       
            
        
      
        # Update global weapon ID
        global weapon_ID
        weapon_ID = self.selected_gun + 1

    def draw(self, surface):
        if self.image != self.image_list[0]:
            display_size = (50, 70)  # final size you want on screen
        else:
            display_size = (100,100)
        if self.weapon_class == self.weapon_classes[0]:
            
            if self.flipped is False:
                
                if self.image != self.image_list[0] or self.image not in self.skinpack7:
                    
                    scaled_image = pygame.transform.scale(self.image, display_size).convert_alpha()
                    scaled_image = saturation(tint_image(adjust_brightness(self.image,self.light_shade),self.tint),self.saturation)
                if self.image == self.image_list[0] or self.image in self.skinpack7:
                    scaled_image = pygame.transform.scale(self.image, display_size).convert_alpha()
                surface.blit(scaled_image, self.rect)
                gun_image = pygame.transform.flip(self.guns[self.selected_gun], False, False)
                gun_position = (self.rect.centerx - 5, self.rect.centery - 25)
                surface.blit(gun_image, gun_position)

            else:
                if self.image != self.image_list[0] or self.image not in self.skinpack7:
                    
                    scaled_flipped = pygame.transform.scale(self.flipped_image, display_size).convert_alpha()
                    scaled_flipped = saturation(tint_image(adjust_brightness(scaled_flipped,self.light_shade),self.tint),self.saturation)
                if self.image == self.image_list[0] or self.image in self.skinpack7:
                    scaled_flipped = pygame.transform.scale(self.flipped_image, display_size).convert_alpha()
                surface.blit(scaled_flipped, self.rect)
                gun_image = pygame.transform.flip(self.guns[self.selected_gun], True, False)
                gun_position = (self.rect.centerx - 40, self.rect.centery - 25)
                surface.blit(gun_image, gun_position)
        elif self.weapon_class == self.weapon_classes[1]:
            if self.flipped is False:
                
                if self.image != self.image_list[0] or self.image not in self.skinpack7:
                    
                    scaled_image = pygame.transform.scale(self.image, display_size).convert_alpha()
                    scaled_image = saturation(tint_image(adjust_brightness(self.image,self.light_shade),self.tint),self.saturation)
                if self.image == self.image_list[0] or self.image in self.skinpack7:
                    scaled_image = pygame.transform.scale(self.image, display_size).convert_alpha()
                surface.blit(scaled_image, self.rect)
                gun_image = pygame.transform.flip(self.close_range_weapons[self.selected_closeweapon], False, False)
                gun_position = (self.rect.centerx - 5, self.rect.centery - 25)
                surface.blit(gun_image, gun_position)
                
                

            else:
                if self.image != self.image_list[0] or self.image not in self.skinpack7:
                    
                    scaled_flipped = pygame.transform.scale(self.flipped_image, display_size).convert_alpha()
                    scaled_flipped = saturation(tint_image(adjust_brightness(scaled_flipped,self.light_shade),self.tint),self.saturation)
                if self.image == self.image_list[0] or self.image in self.skinpack7:
                    scaled_flipped = pygame.transform.scale(self.flipped_image, display_size).convert_alpha()
                surface.blit(scaled_flipped, self.rect)
                gun_image = pygame.transform.flip(self.close_range_weapons[self.selected_closeweapon], True, False)
                gun_position = (self.rect.centerx - 40, self.rect.centery - 25)
                surface.blit(gun_image, gun_position)
                
        elif self.weapon_class == self.weapon_classes[2]:
            if len(self.materials_images_list) > 0:
                
                if self.flipped is False:
                    
                    if self.image != self.image_list[0] or self.image not in self.skinpack7:
                        
                        scaled_image = pygame.transform.scale(self.image, display_size).convert_alpha()
                        scaled_image = saturation(tint_image(adjust_brightness(self.image,self.light_shade),self.tint),self.saturation)
                    if self.image == self.image_list[0] or self.image in self.skinpack7:
                        scaled_image = pygame.transform.scale(self.image, display_size).convert_alpha()
                    surface.blit(scaled_image, self.rect)
                    gun_image = pygame.transform.flip(self.materials_images_list[self.selected_material_slot], False, False)
                    gun_position = (self.rect.centerx - 5, self.rect.centery-5 )
                    surface.blit(gun_image, gun_position)
                    
                    

                else:
                    if self.image != self.image_list[0] or self.image not in self.skinpack7:
                        
                        scaled_flipped = pygame.transform.scale(self.flipped_image, display_size).convert_alpha()
                        scaled_flipped = saturation(tint_image(adjust_brightness(scaled_flipped,self.light_shade),self.tint),self.saturation)
                    if self.image == self.image_list[0] or self.image in self.skinpack7:
                        scaled_flipped = pygame.transform.scale(self.flipped_image, display_size).convert_alpha()
                    surface.blit(scaled_flipped, self.rect)
                    gun_image = pygame.transform.flip(self.materials_images_list[self.selected_material_slot], True, False)
                    gun_position = (self.rect.centerx - 20, self.rect.centery )
                    surface.blit(gun_image, gun_position)
                    
            else:
                if self.flipped is False:
                    
                    if self.image != self.image_list[0] or self.image not in self.skinpack7:
                        
                        scaled_image = pygame.transform.scale(self.image, display_size).convert_alpha()
                        scaled_image = saturation(tint_image(adjust_brightness(self.image,self.light_shade),self.tint),self.saturation)
                    if self.image == self.image_list[0] or self.image in self.skinpack7:
                        scaled_image = pygame.transform.scale(self.image, display_size).convert_alpha()
                    surface.blit(scaled_image, self.rect)
                   
                    

                else:
                    if self.image != self.image_list[0] or self.image not in self.skinpack7:
                        
                        scaled_flipped = pygame.transform.scale(self.flipped_image, display_size).convert_alpha()
                        scaled_flipped = saturation(tint_image(adjust_brightness(scaled_flipped,self.light_shade),self.tint),self.saturation)
                    if self.image == self.image_list[0] or self.image in self.skinpack7:
                        scaled_flipped = pygame.transform.scale(self.flipped_image, display_size).convert_alpha()
                    surface.blit(scaled_flipped, self.rect)
                    
            

        
    def border_check(self):
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.bottom > SCREEN_HEIGHT:
            self.rect.bottom = SCREEN_HEIGHT
        if self.rect.top < 0:
            self.rect.top = 0


#CHANGING COLOUR EFFECT OF THE ENEMY



star_text = '✢✣✤✥✦✧✩✪✫✬✭✮✯✰✱✲✳✴✵✶✷✸✹✺✻✼✽✾✿❀❁❂❃❅❇❈❉❊❋'
stars_types = []
for s in star_text:
    stars_types.append(s)
    

    
    

    
    

def mutate_variants(list1,list2,list3):
    
    for i in list1:
        for j in list2:
            for k in list3:
                yield f'{i}-{j}-{k}'

def load_prefixes():
    with open('prefixes1.txt','r',encoding='utf-8') as file:
        for p1 in file:
            p1 = p1.replace('\n','')
            yield p1
            
    with open('prefixes2.txt','r',encoding='utf-8') as file2:
        for p2 in file2:
            p2 = p2.replace('\n','')
            yield p2
def load_mineral_mutations():
        
    with open('rock species.txt','r',encoding = 'utf-8') as file:
        for rock in file:
            rock = rock.replace('\n','')
            yield rock
            
    with open('gemstone species.txt','r',encoding = 'utf-8') as file:
        for gem in file:
                
            gem = gem.replace('\n','')
            yield gem
            

minerals_mutations_list = list(load_mineral_mutations())
prefixes_list = list(load_prefixes())
def load_mineral_mutations_names_colors(list1):
    seen_acronyms = set()  # Track used acronyms to ensure uniqueness
    
    for color in list1:
        # Skip empty strings (if any)
        if not color:
            continue
            
        # Generate base acronym by taking every other character
        acronym = ''.join([color[i] for i in range(0, min(len(color), 14), 2)])
        
        # If the acronym is empty (unlikely), skip
        if not acronym:
            continue
            
        # Ensure uniqueness by appending a number if needed
       
        yield acronym
colors_list = []
for color in list(colordict.THECOLORS.keys()):
    colors_list.append(color)
for color in list(mcolors.XKCD_COLORS.keys()):
    colors_list.append(color)
for color in list(mcolors.CSS4_COLORS.keys()):
    colors_list.append(color)
for color in list(colornames._colors.keys()):
    colors_list.append(color)

def load_time_periods():
    
    with open('time_periods_gemstone_mutations.txt','r',encoding='utf-8') as file:
        adjs = ['','early','middle','late','ancient','neo','dark','unknown','deep','forgotten']
        prefixes = ['','meso',
                'proter','paleo','ceno','arch','eo','cryo','tono','steno','ecta','caly','statho',
                'oro','rhya','sidero','holo','pleisto','plio','mio','olgio',]
        for t in file:
            t = t.replace('\n','')
            for p in prefixes:
                yield f'{p}{t}'
            for adj in adjs:
                
            
            
                yield f'{adj} {t}'
raw_time_periods = list(load_time_periods())

time_periods = list(raw_time_periods)

short_time_periods = list(load_mineral_mutations_names_colors(time_periods))


            
print(len(short_time_periods))
    
    
short_color_names = list(load_mineral_mutations_names_colors(colors_list))

short_mineral_names = list(load_mineral_mutations_names_colors(minerals_mutations_list))
variants1 = ['quecto','ronto','yocto','zepto','atto','femto','nano','pico','nano','micro','milli',
                                        'centi','deci','Deca','Hecto','Kilo','Mega','Giga','Tera','Peta','Exa','Zetta','Yotta','Ronna','Quetta']

basic_rarity_list= [
   'certain','beginner','basic','common','uncommon','natural','rare','epic','super','extreme','exotic','legendary',
   'jackpot','mythical','ethereal','miracle','blessing','godly','eternal','supreme','insane','prestigious','forsaken','superior',
   'diaboli','superlative','demonic','centurial','prismatic','sidereum','celestial','godforsaken','ultra','unreal','omniscient','forbidden','theoretical',
   'stormal','immesurable','unmatched','ascendent','supergodly','infinite','praiseworthy','monolith','absolute','arcane',
   'liminal','ultimate','beyond','immortal','zenith','universal','starscrouge','virtual','indescribable','unfathomable','exponential',
   'undefined','omet','unknowable','supremiliatic','absolutiful','impeached','immeasupreme','universal manipulating','chromatic',
   'absurd','hantofil','gilded','uber','key','impossible','quantum','transendent','???','omnipotent','tremendous',
   'centillion','hexdecatrix','heptentrimorgulus','secret','conceptualization','theorization','imaginary','timeless',
   'rainbow','undefined'
]  

variants =[]
mutation_variants = ['wet','dry','soggy','drenched','dripping',
                'washed','bathed','saturated','soaked','flooded','sodden',
                'moist','damp','waterlogged','sopping','watered','water-soaked',
                'bedraggled','logged','soppy','flushed','drowned','watery',
                'soused','splashed','submerged','awash','dowsed','humid','rinsed',
                'hydrated','aquaeous','overflowed','irrigated','steeped','dipped',
                'indundated','clammy','dampish','swamped','boggy','dank',
                'sloppy','seepy','deluged','sluiced','wettish','dunked','sunbaked','miry',
                'laved','semimoist','seared','droughty','arid','desertic','bone-dry',
                'parched','hyperarid','ultradry','xerothermic','cold','freezing','chilly','icy','frigid','chill',
                'cool','arctic','frosty','ice-cold','polar','glacial','wintery',
                'shivery','gelid','numbing','chilled','brisk','cooled','coolish',
                'bone-chilling','algid','cryogenic','subzero','frozen','ultracold',
                'subfreezing','iced','frosted','freezedown','absolute zero','boiling','searing',
                'molten','burning','hot','heated','warm','warmed','white-hot','scorching','sweltering',
                'torrid','broiling','superheated','red-hot','roasting','scalding','feverent',
                'fervid','fiery','piping-hot','ardent','blazing','sizzling','glowing-hot','ultrahot',
                'seething','overheated','warmish','toasty','feverish','inflamed','enflamed','meltdown'
                ]
variants1.extend(basic_rarity_list)
variants = [f'{i[0]}{i[2]}{i[4]}' if len(i) > 4 else f'{i[0]}{i[2]}' for i in variants1]
variants2 = variants


variants.extend(  [
            'α',  
            'β',  # beta
            'γ',  # gamma
            'δ',  # delta
            'ε',  # epsilon
            'ζ',  # zeta
            'η',  # eta
            'θ',  # theta
            'ι',  # iota
            'κ',  # kappa
            'λ',  # lambda
            'μ',  # mu
            'ν',  # nu
            'ξ',  # xi
            'ο',  # omicron
            'π',  # pi
            'ρ',  # rho
            'σ',  # sigma
            'τ',  # tau
            'υ',  # upsilon
            'φ',  # phi
            'χ',  # chi
            'ψ',  # psi1F
            'ω'   # omega
        ]

        )


def load_math_operators():
    a = [
        range(0x2A00, 0x2B00),
        range(0x2980, 0x2A00),
        range(0x27C0, 0x27F0),
        range(0x2200, 0x2300),
        range(0x2190,0x21FF),
        range(0x27F0,0X27FF),
        range(0x2900,0x297F),
        range(0x1F800,0X1F8FF),
        range(0x2B00,0x2BFF)
        
        
                
            ]
    for b in a:
        for c in b:
            yield chr(c)
math_operators = list(load_math_operators())

        
alchemical_symbols =[]
for c in range(0x1F700,0x1F77F+1):
    alchemical_symbols.append(chr(c))
print(alchemical_symbols)


def load_mineral_locations_mutation():
    path = 'mutations/mineral_mutations_locations'
    paths = []
    for filename in os.listdir('mutations/mineral_mutations_locations'):
        if filename.lower().endswith('.txt'):
        
            txt_path = os.path.join(path,filename)
            paths.append(txt_path)
    for p in paths:
        with open(f'{p}','r',encoding = 'utf-8') as file:
            for word in file:
                yield word
                
locations_list = list(load_mineral_locations_mutation())
short_locations_list = list(load_mineral_mutations_names_colors(locations_list))

                    
                    
                   





def load_tiers_final():
    
    for t in 'abcdefghijklmnopqrstuvwxyz'.upper():
        yield f'{t}'
        for m in math_operators:
            yield f'{t}{m}' 

tiers_final = list(load_tiers_final())


def generate(a, d,f):
    """For lists too big to convert to numpy"""
    size = len(d)
    for _ in range(a):
        e = d[random.randint(0, size-1)]
        yield e
    for _ in range(a):
        f.append(d.index(e)/100000)
        
        

        
        
    
#ENEMY CLASS
class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y,marcher,march_x_direction,march_y_direction,LVL):
        super().__init__()
        
        self.size = 0
        self.marcher = marcher
        self.flipped = False
        self.chance = random.randint(1,50)
        self.march_x = march_x_direction
        self.march_y = march_y_direction
        self.LVL = LVL
     
 
        
     

        self.types = ['regular','crawler','darkbot','detonator','droid','float','glacier',
                      'guardian','hover','sentryt1','sentryt2','icicle','bound','anthro','proto','haulbot','darkbotmk2','bound2',
                      'crystalloid','dripstoneling','bug','glitch','error','critical_error','crash','omnibotvx1','omnibotvx2','omnibotvx3',
                      'omnibotvx4','omnibotvx5','omnibotvx6','omnibotvx7','omnibotvx8',
                      'alpha_regular','beta_regular''gamma_regular',
                      'delta_regular','epsilon_regular','zeta_regular','eta_regular','theta_regular','iota_regular','kappa_regular','lambda_regular',
                      'mu_regular','nu_regular','xi_regular','omicron_regular','pi_regular','rho_regular','sigma_regular','tau_regular',
                      'upsilon_regular','phi_regular','chi_regular','psi_regular','omega_regular',
                      #enemy type 55>
                      'alpha_crawler','beta_crawler''gamma_crawler',
                      'delta_crawler','epsilon_crawler','zeta_crawler','eta_crawler','theta_crawler','iota_crawler','kappa_crawler','lambda_crawler',
                      'mu_crawler','nu_crawler','xi_crawler','omicron_crawler','pi_crawler','rho_crawler','sigma_crawler','tau_crawler',
                      'upsilon_crawler','phi_crawler','chi_crawler','psi_crawler','omega_crawler']
        
        self.health_mutation_chance = random.randint(1,5)
        self.deathsplit_mutation_chance = random.randint(1,20)
        self.mutation_types = ['health','deathsplit','speed']
        self.health_mutations = ['quecto','ronto','yocto','zepto','atto','femto','nano','pico','nano','micro','milli',
                                 'centi','deci','Deca','Hecto','Kilo','Mega','Giga','Tera','Peta','Exa','Zetta','Yotta','Ronna','Quetta']
        self.deathsplit_mutations = ['1','2','3']
        self.speed_mutations = ['Δ1','Δ2','Δ3','Δ4','Δ5','Δ6']
        self.material_chance = random.randint(1,50)
        
        #self.material_chance = 1
      
        
        
        self.stars_types = stars_types
        self.star_mutation = False
        self.mutations = []
        self.mineral_mutation = False
        self.mineral_mutation_type = 0
        self.mineral_name = 0
        self.mineral_quality_mutations_long = ['shiny','dull','clear','unclear','pure','impure','intact','cracked','smooth','rough',
                                          'tumbled','crystal','geode','molten','ionized','oxidised','ore','reflective','refractive',
                                          'translucent','crude','refined','glowing','sharp','interstellar','hollow']
        
        self.mineral_quality_mutations = list(load_mineral_mutations_names_colors(self.mineral_quality_mutations_long))
        
        
        self.pet_drop_chance = random.randint(1,150)
        self.mineral_mutation_chance = random.randint(1,2)
        self.star_mutation_chance = random.randint(1,3)
        self.mineral_quality_mutation_chance = 0
        self.mineral_quality_mutation = 0
        self.variant_mutated_chance = random.randint(1,4)
        self.variant_mutated = False
        self.variant_mutation = ''
        self.variant_mutation_num = 0
        self.mutation_variants_list = mutation_variants
        self.variant_mutation_multiple_chance = 0
        self.variant_mutations = []
        self.variant_mutation_multipliers = []
        self.variant_mutation_multiplier = 0
        self.variant_mutations_prefixes = []
        self.variant_mutation_prefixes_num_on_mutation = 0
        self.variant_mutation_prefixes_num = 0
        self.variant_mutation_prefixes_multiplier = 0
        self.variant_mutations_prefixes_list = []
        self.variant_mutations_prefixes_chance = 0
        self.variant_mutation_num_on_mutation_chance = 0
        #self.minerals_list:7982
        
        
        #self.minerals_names_list:7958
        #self.colour_list:3328
        #self.minerals_colors_list:3216  
        self.colour_list = colors_list
        self.small_mutations = alchemical_symbols
        self.small_mutations_chance = random.randint(1,5)
        #self.small_mutations_chance = 1
        self.small_mutations_text = f''
        self.small_mutated = False
        self.small_colortext = f'None'
        self.small_health = 0
        self.mineral_quality_mutation_long = 0
        self.mutation_variant_text = ''
        self.variant_colortext = f'None'
        self.variant_base_mutation = ''
        self.variant_base_mutations = []
        
        
        self.colortext = f'None'
        self.colortext2 = f'None'
        self.colorname = 0
        self.mineral_name_true = 0
        self.minerals_list = minerals_mutations_list
        self.minerals_names_list = short_mineral_names
        self.minerals_colors_list = short_color_names
        self.star_text = 0
        self.star_colortext = 0
        self.star_strength = 0
        self.minerals_locations_mutation_chance = 0
        self.mineral_location = 0
        self.mineral_long_location = 0
        
      
        self.mineral_time_periods_mutation_true = 0
        self.mineral_time_periods_mutation = 0
        self.mineral_time_period =  0
        self.long_mineral_time_period = 0
        self.speed_mutation = 0
        self.speed_mutation_chance = random.randint(1,5)
        self.speed_mutated = False
        
      
        
        self.mineral_locations = list(locations_list)
        self.short_mineral_locations = list(short_locations_list)
        self.mineral_time_periods = list(short_time_periods)
        self.long_mineral_time_periods = list(time_periods)
        
        
        
        
        


        
        
        if self.mineral_mutation_chance == 1:
            self.mutated = True
            self.mineral_mutation = True
           
            self.mineral_mutation_type = random.choice(self.minerals_list)
            
            
            self.mineral_name = self.minerals_names_list[self.minerals_list.index(self.mineral_mutation_type)-1]
            self.random_color = random.choice(self.minerals_colors_list)
            self.colortext2 = self.colour_list[self.minerals_colors_list.index(self.random_color)]
             
            self.colorname = self.minerals_colors_list[self.minerals_colors_list.index(self.random_color)-1]
            self.mineral_full_name = self.minerals_list[self.minerals_names_list.index(self.mineral_name)-1                            ]
            self.mineral_name_true = self.minerals_list[self.minerals_names_list.index(self.mineral_name)-1                            ]
            self.full_color_name = self.colour_list[self.minerals_colors_list.index(self.colorname)]
            self.mineral_name = f'{self.colorname}-{self.mineral_name}'
            self.mineral_full_name = f'{self.full_color_name}-{self.mineral_full_name}'
            self.mineral_time_periods_mutation_true = random.randint(1,5)
            #self.mineral_time_periods_mutation_true = 5
            self.minerals_locations_mutation_chance = random.randint(1,3)
            #self.minerals_locations_mutation_chance = 1
            self.mineral_quality_mutation_chance =  random.randint(1,8)
            #self.mineral_quality_mutation_chance = 8
            
                
            if self.minerals_locations_mutation_chance == 1:
                
                self.mineral_location = random.choice(self.short_mineral_locations)
                self.mineral_long_location = self.mineral_locations[self.short_mineral_locations.index(self.mineral_location)]
                self.mineral_name = f'{self.mineral_location}-{self.mineral_name}'
                print('location mutation detected: ')
             
                print(f'location:{self.mineral_location}')
                print(f'long location:{self.mineral_long_location}')
                print(f'color:{self.colorname}')
            if self.mineral_time_periods_mutation_true == 5 :
                
                self.mineral_time_periods_mutation = True
                self.mineral_time_period = random.choice(self.mineral_time_periods)
                self.long_mineral_time_period = self.long_mineral_time_periods[self.mineral_time_periods.index(self.mineral_time_period)]
                self.mineral_name = f'{self.mineral_time_period}-{self.mineral_name}'
             
                print(self.long_mineral_time_period)
                print('time_period_mutation= True')
            if self.mineral_quality_mutation_chance == 8:
               
                self.mineral_quality_mutation = random.choice(self.mineral_quality_mutations)
                self.mineral_quality_mutation_long = self.mineral_quality_mutations_long[self.mineral_quality_mutations.index(self.mineral_quality_mutation)]
                self.mineral_name = f'{self.mineral_quality_mutation}-{self.mineral_name}'
                print('quality mutation detected:')
                
                print(f'mutation long name:{self.mineral_quality_mutation_long}')
            self.mineral_name = self.mineral_name
            print(f'final_name:{self.mineral_name }')
        if self.variant_mutated_chance == 1:
            self.mutation_variants_list = mutation_variants.copy()
            
            
            self.mutated = True
            self.variant_mutated = True
            self.variant_mutation = random.choice(self.mutation_variants_list)
            self.variant_mutations.append(self.variant_mutation)
            
            self.variant_colortext = random.choice(self.colour_list)
            self.variant_mutation_multiple_chance = random.randint(1,10)
            continue_chance = 0.5
            while True:
    # Roll for another mutation
                if random.random() > continue_chance:
                    break  # Stop if chance fails
                
                # Add a new mutation
                self.variant_mutation = random.choice(self.mutation_variants_list)
                self.variant_mutations.append(self.variant_mutation)
                
                
                # Optional: Reduce chance for next mutation (e.g., decay by 10%)
                                 
                                                        
            
                
            self.variant_mutations_prefixes_chance = 1
            if self.variant_mutations_prefixes_chance == 1:
                self.variant_mutations_prefixes_list = prefixes_list.copy()
                print(len(self.variant_mutations_prefixes_list))
                self.variant_mutation_prefixes_num = random.randint(1,len(self.variant_mutations))
                #self.variant_mutation_prefixes_num_on_mutation = random.randint(1,len(self.variant_mutations_prefixes_list))
                self.variant_mutation_prefixes_num_on_mutation = 1
                self.variant_mutation_num_on_mutation_chance = random.randint(10,20)
                if self.variant_mutation_num_on_mutation_chance == 10:
                    self.variant_mutation_num_on_mutation = random.randint(1,5)
                    self.variant_mutation_num_on_mutation_chance = random.randint(30,40)
                    if self.variant_mutation_num_on_mutation_chance == 30:
                        self.variant_mutation_num_on_mutation = random.randint(1,10)
                        self.variant_mutation_num_on_mutation_chance = random.randint(50,60)
                        if self.variant_mutation_num_on_mutation_chance == 50:
                            self.variant_mutation_num_on_mutation = random.randint(1,15)
                            self.variant_mutation_num_on_mutation_chance = random.randint(70,80)
                            if self.variant_mutation_num_on_mutation_chance == 70:
                                self.variant_mutation_num_on_mutation = random.randint(1,20)
                                self.variant_mutation_num_on_mutation_chance = random.randint(90,100)
                                if self.variant_mutation_num_on_mutation_chance == 90:
                                    self.variant_mutation_num_on_mutation = random.randint(1,25)
                                    self.variant_mutation_num_on_mutation_chance = random.randint(110,120)
                                    if self.variant_mutation_num_on_mutation_chance == 110:
                                        self.variant_mutation_num_on_mutation = random.randint(1,30)
                                        self.variant_mutation_num_on_mutation_chance = random.randint(130,140)
                                        if self.variant_mutation_num_on_mutation_chance == 130:
                                            self.variant_mutation_num_on_mutation = random.randint(1,35)
                                            self.variant_mutation_num_on_mutation_chance = random.randint(150,160)
                                            if self.variant_mutation_num_on_mutation_chance == 150:
                                                self.variant_mutation_num_on_mutation = random.randint(1,40)
                                                self.variant_mutation_num_on_mutation_chance = random.randint(170,180)
                                                if self.variant_mutation_num_on_mutation_chance == 170:
                                                    self.variant_mutation_num_on_mutation = random.randint(1,45)
                                                    self.variant_mutation_num_on_mutation_chance = random.randint(190,200)
                                                    if self.variant_mutation_num_on_mutation_chance == 190:
                                                        self.variant_mutation_num_on_mutation = random.randint(1,50)
                                                        
                                                
                                                   
                            
                
                
                
               
                
                b = []
                    
                for i in range(self.variant_mutation_prefixes_num):
                    a = random.choice(self.variant_mutations)
                    
                    self.variant_mutations.remove(a)
                    
                    self.variant_base_mutation = a
                    self.variant_base_mutations.append(self.variant_base_mutation)
                    d = ''.join(list(generate(self.variant_mutation_prefixes_num_on_mutation,self.variant_mutations_prefixes_list,self.variant_mutation_multipliers))) + a
                    
                    
                    self.variant_mutations.append(d)
                    
                    
                    
            g = Counter(self.variant_mutations)
            h = list(g.values())
            for num in h:
                if num > 1:
                    j = h.index(num)
                    self.variant_mutations.pop(j)
                else:
                    pass
                    
                    
            
                    
                    
                
                
            self.mutation_variant_text = ','.join(self.variant_mutations)
            print(self.mutation_variant_text)
            print(len(self.variant_mutations))
            for v in self.variant_mutations:
                # First try exact match
                if v in mutation_variants:
                    self.variant_mutation_multipliers.append(mutation_variants.index(v))
                else:
                    # Fall back to substring search
                    match = next((m for m in mutation_variants if m in v), None)
                    if match:
                        self.variant_mutation_multipliers.append(mutation_variants.index(match))
                    else:
                        print(f"Warning: No valid mutation found for '{v}'")
                        
                        
                        
    # Check if any substring of `m` is in `mutation_variants`
                        f = next((i for i in mutation_variants if i in v), None)
                        if f is not None:
                            self.variant_mutation_multipliers.append(mutation_variants.index(f))
                        else:
                            print(f"No matching substring found in: {i}")
    # Check if any substring of `m` is in `mutation_variants`


    
                            
                            
                            
                        
                        self.variant_mutation_multipliers.append(mutation_variants.index(self.variant_base_mutation))
          
                    
                    
                    
                
                    
                        
            
                        
                    
                    
                   
                    
                
            for m in self.variant_mutation_multipliers:
                self.variant_mutation_multiplier += m                
                
            
            print('variant enemy detected')
      
            
                                                        
        else:
            pass
                                                            
   
            
        if self.star_mutation_chance == 1:
            self.star_mutation = True
            self.mutated = True
            self.star_text = ''.join(self.stars_types[random.randint(0,len(self.stars_types)-1)] for i in range(random.randint(1,7)) )
            self.star_colortext = random.choice(self.colour_list)
            
            for s in star_text:
               
                self.star_strength += int(self.stars_types.index(s))
            
            
        else:
            pass
        if self.small_mutations_chance == 1:
            self.small_mutated = True
            self.mutated = True
            self.small_mutations_text = ''.join(self.small_mutations[random.randint(0,len(self.small_mutations)-1)] for i in range(random.randint(1,12))
                                                )
            self.small_colortext = random.choice(self.colour_list)
     
            for c in self.small_mutations_text:
                self.small_health += self.small_mutations.index(c)+1
            self.small_health += self.colour_list.index(self.small_colortext)
            
        else:
            pass
             
            
     
        
        
        
        
        self.status = None
        

        
        self.rarity_chance =0
        self.rarity = None
        self.variants = variants
        self.variants2 = variants2
        self.tiers_final = tiers_final
        self.tiers_final2 = tiers_final
        
        
           
        

     
       
        
        
        
        self.mutated = None
        self.mutation_type = 0
        
        self.mutations = []
        self.rare = 0
        self.rare_level = None
        self.variants2_level = None
        self.variants_level = None
        self.tiers_final_level = None
        self.tiers_final_level2 = None
        self.split_num = 0
        self.health_mutation = f''
        self.deathsplit_mutation = f''
        self.deathsplit_mutated= None
        self.health_mutated = None
        
        
        
        self.rare_status = random.randint(1,2)
        if self.rare_status == 1:
            self.rare = True
        else:
            self.rare = False
            
        
        self.type = None
        if index == 0:
            self.type = self.types[0]
            #self.type = random.choice([self.types[0],self.types[25],self.types[26],self.types[27],self.types[28],self.types[29],self.types[30],self.types[31],self.types[32]])
            #self.type = random.choice(['regular','alpha_regular','beta_regular''gamma_regular',
                      #'delta_regular','epsilon_regular','zeta_regular','eta_regular','theta_regular','iota_regular','kappa_regular','lambda_regular',
                      #'mu_regular','nu_regular','xi_regular','omicron_regular','pi_regular','rho_regular','sigma_regular','tau_regular',
                      #'upsilon_regular','phi_regular','chi_regular','psi_regular','omega_regular'])
        elif index == 1:
            self.type = self.types[13]
        elif index == 2:
            self.type = self.types[12]
        elif index == 3:
            self.type = random.choice([self.types[3],self.types[4]
                                       ,self.types[5],self.types[2],self.types[7],self.types[8],self.types[9],self.types[10]])
        elif index == 4:
            self.type = self.types[1]
        elif index == 5:
            self.type = random.choice([self.types[6],self.types[11]])
        elif index == 6:                      
            self.type = random.choice([self.types[2],self.types[1],self.types[3]])
        elif index == 7:
            self.type = random.choice([self.types[9],self.types[10]])
        elif index == 8:
            self.type = self.types[3]
        elif index == 9:
            self.type = random.choice([self.types[5],self.types[8]])
        elif index == 10:
            self.type = self.types[14]
        elif index == 11:
            self.type = random.choice([self.types[7],self.types[15]])
        elif index == 12:
            self.type = random.choice([self.types[2],self.types[16]])
        elif index == 13:
            self.type = random.choice(self.types[4],self.types[9])
        elif index == 14:
            self.type = random.choice([self.types[12],self.types[17]])
        elif index == 15:
            self.type = self.types[18]
        elif index == 16:
            self.type = self.types[19]
        elif index == 17:
            self.type = random.choice([self.types[18],self.types[19]])
        elif index == 18:
            self.type = random.choice([self.types[25],self.types[26],self.types[27],self.types[28],self.types[29],self.types[30],self.types[31],self.types[32]])
        elif index == 19:
            self.type = self.types[random.randint(0,32)]
        if self.type in self.types:
            if self.health_mutation_chance != 5:
                self.health_mutated = False
            elif self.health_mutation_chance == 5:
                self.health_mutated = True
                self.mutated = True
                self.health_mutation = random.choice(self.health_mutations)
                self.mutations.append(self.health_mutation)
                #deathsplit mutations mechanism
            if self.deathsplit_mutation_chance != 20:
                self.deathsplit_mutated = False
            elif self.deathsplit_mutation_chance == 20:
                self.deathsplit_mutated = True
                self.mutated = True
                self.deathsplit_mutation = random.choice(self.deathsplit_mutations)
            self.mutations.append(self.deathsplit_mutation)
            if self.speed_mutation_chance == 5:
                self.mutated = True
                self.speed_mutated = True
                self.speed_mutation = random.choice(self.speed_mutations)
                self.mutations.append(self.speed_mutation)
                print(self.speed_mutation)
                
                print('speed_enemy_spawned')
        elif index == 20:
            self.type = random.choice([self.types[random.randint(33,55)],self.types[random.randint(56,78)]])
        
            
            
            
            
        if self.rare == True:
            
          
            self.rarity_chance = random.randint(1,500)
            
            if self.rarity_chance < 400:
                
                self.status = 'tier1'
                self.variants2_level = self.variants2[random.randint(0,12)]
                self.tiers_final_level2 = random.choice(self.tiers_final2)
                self.variants_level = self.variants[random.randint(0,12)]
                self.tiers_final_level = random.choice(self.tiers_final)
                self.colortext = random.choice(self.colour_list)
              
                self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                
                self.rarity_chance = random.randint(400,800)
                if self.rarity_chance < 700 and self.rarity_chance >= 400:
                    
                    self.status = 'tier2'
                    
                    self.variants2_level = self.variants2[random.randint(13,26)]
                    self.tiers_final_level2 = random.choice(self.tiers_final2)
                    self.variants_level = self.variants[random.randint(13,26)]
                    self.tiers_final_level = random.choice(self.tiers_final)
                    self.colortext = random.choice(self.colour_list)
                  
                    self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                    self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                    
                    self.rarity_chance = random.randint(800,1100)
                    if self.rarity_chance < 1000 and self.rarity_chance >= 700:
                        
                        self.status = 'tier3'
                        self.variants2_level = self.variants2[random.randint(27,40)]
                        self.tiers_final_level2 = random.choice(self.tiers_final2)
                        self.variants_level = self.variants[random.randint(27,40)]
                        self.tiers_final_level = random.choice(self.tiers_final)
                        self.colortext = random.choice(self.colour_list)
                      
                        self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                        self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                       
                        self.rarity_chance = random.randint(1000,1400)
                        if self.rarity_chance <1300 and self.rarity_chance >= 1000:
                        
                            
                            self.status = 'tier4'
                            self.variants2_level = self.variants2[random.randint(41,54)]
                            self.tiers_final_level2 = random.choice(self.tiers_final2)
                            self.variants_level = self.variants[random.randint(41,54)]
                            self.tiers_final_level = random.choice(self.tiers_final)
                            self.colortext = random.choice(self.colour_list)
                            
                            self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                            self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                            
                            self.rarity_chance = random.randint(1300,1700)
                            if self.rarity_chance < 1600 and self.rarity_chance >= 1300:
                                            
                                            
                                self.status = 'tier5'
                                self.variants2_level = self.variants2[random.randint(55,68)]
                                self.tiers_final_level2 = random.choice(self.tiers_final2)
                                self.variants_level = self.variants[random.randint(55,68)]
                                self.tiers_final_level = random.choice(self.tiers_final)
                                self.colortext = random.choice(self.colour_list)
                                
                                self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                                self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                                
                                self.rarity_chance = random.randint(1600,2000)
                                if self.rarity_chance  < 1900 and self.rarity_chance >= 1600:
                                    self.status = 'tier6'
                                    

                                    self.variants2_level = self.variants2[random.randint(69,82)]
                                    self.tiers_final_level2 = random.choice(self.tiers_final2)
                                    self.variants_level = self.variants[random.randint(69,82)]
                                    self.tiers_final_level = random.choice(self.tiers_final)
                                    self.colortext = random.choice(self.colour_list)
                                    
                                    self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                                    self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                                  
                                    self.rarity_chance = random.randint(1900,2300)
                                    if self.rarity_chance < 2200 and self.rarity_chance >= 1900:
                                        
                                        self.status = 'tier7'
                                        self.variants2_level = self.variants2[random.randint(83,96)]
                                        self.tiers_final_level2 = random.choice(self.tiers_final2)
                                        self.variants_level = self.variants[random.randint(83,96)]
                                        self.tiers_final_level = random.choice(self.tiers_final)
                                        self.colortext = random.choice(self.colour_list)
                                        
                                        self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                                        self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                                        
                                        self.rarity_chance = random.randint(2200,2600)
                                        if self.rarity_chance < 2500 and self.rarity_chance >= 2200:
                                            
                                            
                                            self.status = 'tier8'
                                            self.variants2_level = self.variants2[random.randint(97,110)]
                                            self.tiers_final_level2 = random.choice(self.tiers_final2)
                                            self.variants_level = self.variants[random.randint(97,110)]
                                            self.tiers_final_level = random.choice(self.tiers_final)
                                            self.colortext = random.choice(self.colour_list)
                                            
                                            self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                                            self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                                            
                                            self.rarity_chance = random.randint(2500,2900)
                                            if self.rarity_chance < 2800 and self.rarity_chance >= 2500:
                                                
                                                
                                                self.status = 'tier9'
                                                self.variants2_level = self.variants2[random.randint(111,124)]
                                                self.tiers_final_level2 = random.choice(self.tiers_final2)
                                                self.variants_level = self.variants[random.randint(111,124)]
                                                self.tiers_final_level = random.choice(self.tiers_final)
                                                self.colortext = random.choice(self.colour_list)
                                                
                                                self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                                                self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                                                
                                                self.rarity_chance = random.randint(2800,3200)
                                                if self.rarity_chance < 3100 and self.rarity_chance >= 2800:
                                                    
                                                    
                                                    self.status = 'tier10'
                                                    self.variants2_level = self.variants2[random.randint(125,136)]
                                                    self.tiers_final_level2 = random.choice(self.tiers_final2)
                                                    self.variants_level = self.variants[random.randint(125,136)]
                                                    self.tiers_final_level = random.choice(self.tiers_final)
                                                    self.colortext = random.choice(self.colour_list)
                                                    
                                                    self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                                                    self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
        else:
            self.rarity = None

            
                
            

                

        self.size = random.randint(40,60)
        if self.mineral_time_periods_mutation == True:
            self.size = self.size*1.5
        self.rarity
      
        
        enemy_image = pygame.image.load('enemy images/enemy1.png').convert_alpha()  # Update this if you have multiple enemy types

        
        
        if self.type == self.types[0] or self.type == self.types[33] or self.type == self.types[34] or self.type == self.types[35] or  self.type == self.types[36] or self.type == self.types[37] or self.type == self.types[37] or self.type == self.types[38]or self.type == self.types[39] or self.type == self.types[40]  or self.type == self.types[41]  or self.type == self.types[42]  or self.type == self.types[43] or self.type == self.types[44] or self.type == self.types[45] or self.type == self.types[46] or self.type == self.types[47]or self.type == self.types[48] or self.type == self.types[49]or self.type == self.types[50]or self.type == self.types[51]or self.type == self.types[52]or self.type == self.types[53]or self.type == self.types[54]or self.type == self.types[55]:
            self.image_list = [

            
                pygame.transform.scale(
                    pygame.image.load(f'enemy images/enemy{i}.WebP').convert_alpha(), (int(self.size), int(self.size))
                )
                for i in range(16)
            ]
        if self.type == self.types[1]or self.type == self.types[56] or self.type == self.types[57] or self.type == self.types[58] or  self.type == self.types[59] or self.type == self.types[60] or self.type == self.types[61] or self.type == self.types[62]or self.type == self.types[63] or self.type == self.types[64]  or self.type == self.types[65]  or self.type == self.types[66]  or self.type == self.types[67] or self.type == self.types[68] or self.type == self.types[69] or self.type == self.types[70] or self.type == self.types[71]or self.type == self.types[72] or self.type == self.types[73]or self.type == self.types[74]or self.type == self.types[75]or self.type == self.types[76]or self.type == self.types[77]or self.type == self.types[78]:
            
            self.crawler_image_list = [
            
                
            
        
                pygame.transform.scale(
                    pygame.image.load(f'enemy images/crawler_images/costume{i}.png').convert_alpha(),(self.size,self.size)
                )for i in range(2,21)
                ]
        if self.type == self.types[2]:
            
            self.darkbot_image_list = [
                
            
        
                pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/darkest_bot_images/costume{i}.png'
                    ).convert_alpha(),
                    (self.size,self.size)
                ) for i in range(1,20)]
        if self.type == self.types[3]:
            
            self.detonator_images_list = [
            
        
                pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/detonator_images/costume{i}.png'
                    ).convert_alpha(),(self.size,self.size)
                )for i in range(1,20)]
        if self.type == self.types[4]:
            
            self.droid_images_list =[
            
        
                pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/droid_images/costume{i}.png'
                    ).convert_alpha(),(self.size,self.size)
                )for i in range(1,50)]
        if self.type == self.types[5]:
            
            self.float_images_list = [

                pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/float_images/costume{i}.png'
                    ).convert_alpha(),(self.size,self.size)
                )for i in range(1,40)]
        if self.type == self.types[6]:
            
            self.glacier_images_list = [
            
        
                pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/glacier_images/costume{i}.png'
                    ).convert_alpha(),(self.size,self.size)
                )for i in range(1,20)]
        if self.type == self.types[7]:
            
            self.guardian_images_list = [
                
            
            

                pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/guardian_images/costume{i}.png'
                    ).convert_alpha(),(self.size,self.size)
                )for i in range(1,10)
            ]
        if self.type == self.types[8]:
            
            self.hover_images_list = [
                
            
            
        
                pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/hover_images/costume{i}.png'
                    ).convert_alpha(),(self.size,self.size)
                )for i in range(1,63)]
        if self.type == self.types[9]:
            
            self.sentryt1_images_list = [
            
    
                pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/player_images/costume{i}.png'
                    ).convert_alpha(),(self.size,self.size)
                )for i in range(1,79)]
        if self.type == self.types[10]:
            
            self.sentryt2_images_list = [
            
        
                pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/player_images/skin{i}.png'
                    ).convert_alpha(),(self.size,self.size)
                )for i in range(1,266)]
        if self.type == self.types[11]:
            
            self.icicles_images_list = [
            
        
            pygame.transform.scale(
                pygame.image.load(
                    f'enemy images/icicle_images/costume{i}.png'
                ).convert_alpha(),(self.size,self.size)
                )for i in range(1,20)]
        if self.type == self.types[12]:
            
            self.bound_images_list = [
            
        
                pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/meatshield_images/costume{i}.png'
                    ).convert_alpha(),(self.size,self.size)
                )for i in range(2,218)]
        if self.type == self.types[13]:
            
            self.anthro_images_list = [
            
        
                pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/special_enemy_t1_images/costume{i}.png'
                    ).convert_alpha(),(self.size,self.size)
                )for i in range(2,209)]
        if self.type == self.types[14]:
            
            self.proto_images_list = [
            
        
                pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/proto_images/costume{i}.png'
                    ).convert_alpha(),(self.size,self.size)
                )for i in range(1,76)]
        if self.type == self.types[15]:
            
            self.haulbot_images_list = [
            
        
                pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/haulbot_images/costume{i}.png'
                    ).convert_alpha(),(self.size,self.size)
                )for i in range(1,20)]
        if self.type == self.types[16]:
            self.darkbotmk2_images_list = [
                
                pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/darkbotmk2_images/costume{i} (1).png'
                    ).convert_alpha(),(self.size,self.size))
                for i in range(1,20)
            ]
            self.darkbotmk2_images_list.extend(
                 pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/darkbotmk2_images/costume{i}.png'
                    ).convert_alpha(),(self.size,self.size))
                for i in range(21,30)
            )
        if self.type == self.types[17]:
            self.bound2_images_list = []
            bound2_path = 'enemy images/bound2_images'
            for filename in os.listdir(bound2_path):
                if filename.lower().endswith('.png'):
                    bound2_image_path = os.path.join(bound2_path,filename)
                    image = pygame.transform.scale(pygame.image.load(bound2_image_path).convert_alpha(),(self.size,self.size))
                    self.bound2_images_list.append(image)
  
        if self.type == self.types[18]:
            self.crystalloid_images_list = []
            crystalloid_path = 'enemy images/crystalloid_images'
            for filename in os.listdir(crystalloid_path):
                if filename.lower().endswith('.png'):
                    crystalloid_image_path = os.path.join(crystalloid_path,filename)
                    image = pygame.transform.scale(pygame.image.load(crystalloid_image_path).convert_alpha(),(self.size,self.size))
                    self.crystalloid_images_list.append(image)
        if self.type == self.types[19]:
            self.dripstoneling_images_list = []
            dripstoneling_path = 'enemy images/dripstoneling_images'
            for filename in os.listdir(dripstoneling_path):
                if filename.lower().endswith('.png'):
                    dripstoneling_image_path = os.path.join(dripstoneling_path,filename)
                    image = pygame.transform.scale(pygame.image.load(dripstoneling_image_path).convert_alpha(),(self.size,self.size))
                    self.dripstoneling_images_list.append(image)
                    
        if self.type == self.types[20]:
            self.image = pygame.transform.scale(pygame.image.load(f'enemy images/bug_images/bug.png').convert_alpha(),(self.size,self.size))

        if self.type == self.types[21]:
            self.image = pygame.transform.scale(pygame.image.load(f'enemy images/glitch_images/glitch.png').convert_alpha(),(self.size,self.size))
            
        if self.type == self.types[22]:
            self.image = pygame.transform.scale(pygame.image.load(f'enemy images/error_images/error.png').convert_alpha(),(self.size,self.size))
        if self.type == self.types[23]:
            self.image = pygame.transform.scale(pygame.image.load(f'enemy images/critical_error_images/critical_error.png').convert_alpha(),(self.size,self.size))
            
        if self.type == self.types[24]:
            self.image = pygame.transform.scale(pygame.image.load(f'enemy images/crash_images/crash.png').convert_alpha(),(self.size,self.size))
        if self.type == self.types[25]:
            self.omnibotvx1_images_list = []
            omnibotvx1_path = 'enemy images/omnibotvx1_images'
            for filename in os.listdir(omnibotvx1_path):
                if filename.lower().endswith('.png'):
                    omnibotvx1_image_path = os.path.join(omnibotvx1_path,filename)
                    image = pygame.transform.scale(pygame.image.load(omnibotvx1_image_path).convert_alpha(),(self.size,self.size))
                    self.omnibotvx1_images_list.append(image)
        if self.type == self.types[26]:
            self.omnibotvx2_images_list = []
            omnibotvx2_path = 'enemy images/omnibotvx2_images'
            for filename in os.listdir(omnibotvx2_path):
                if filename.lower().endswith('.png'):
                    omnibotvx2_image_path = os.path.join(omnibotvx2_path,filename)
                    image = pygame.transform.scale(pygame.image.load(omnibotvx2_image_path).convert_alpha(),(self.size,self.size))
                    self.omnibotvx2_images_list.append(image)
        if self.type == self.types[27]:
            self.omnibotvx3_images_list = []
            omnibotvx3_path = 'enemy images/omnibotvx3_images'
            for filename in os.listdir(omnibotvx3_path):
                if filename.lower().endswith('.png'):
                    omnibotvx3_image_path = os.path.join(omnibotvx3_path,filename)
                    image = pygame.transform.scale(pygame.image.load(omnibotvx3_image_path).convert_alpha(),(self.size,self.size))
                    self.omnibotvx3_images_list.append(image)
        if self.type == self.types[28]:
            self.omnibotvx4_images_list = []
            omnibotvx4_path = 'enemy images/omnibotvx4_images'
            for filename in os.listdir(omnibotvx4_path):
                if filename.lower().endswith('.png'):
                    omnibotvx4_image_path = os.path.join(omnibotvx4_path,filename)
                    image = pygame.transform.scale(pygame.image.load(omnibotvx4_image_path).convert_alpha(),(self.size,self.size))
                    self.omnibotvx4_images_list.append(image)
        if self.type == self.types[29]:
            self.omnibotvx5_images_list = []
            omnibotvx5_path = 'enemy images/omnibotvx5_images'
            for filename in os.listdir(omnibotvx5_path):
                if filename.lower().endswith('.png'):
                    omnibotvx5_image_path = os.path.join(omnibotvx5_path,filename)
                    image = pygame.transform.scale(pygame.image.load(omnibotvx5_image_path).convert_alpha(),(self.size,self.size))
                    self.omnibotvx5_images_list.append(image)
        if self.type == self.types[30]:
            self.omnibotvx6_images_list = []
            omnibotvx6_path = 'enemy images/omnibotvx6_images'
            for filename in os.listdir(omnibotvx6_path):
                if filename.lower().endswith('.png'):
                    omnibotvx6_image_path = os.path.join(omnibotvx6_path,filename)
                    image = pygame.transform.scale(pygame.image.load(omnibotvx6_image_path).convert_alpha(),(self.size,self.size))
                    self.omnibotvx6_images_list.append(image)
        if self.type == self.types[31]:
            self.omnibotvx7_images_list = []
            omnibotvx7_path = 'enemy images/omnibotvx7_images'
            for filename in os.listdir(omnibotvx7_path):
                if filename.lower().endswith('.png'):
                    omnibotvx7_image_path = os.path.join(omnibotvx7_path,filename)
                    image = pygame.transform.scale(pygame.image.load(omnibotvx7_image_path).convert_alpha(),(self.size,self.size))
                    self.omnibotvx7_images_list.append(image)
        if self.type == self.types[32]:
            self.omnibotvx8_images_list = []
            omnibotvx8_path = 'enemy images/omnibotvx8_images'
            for filename in os.listdir(omnibotvx8_path):
                if filename.lower().endswith('.png'):
                    omnibotvx8_image_path = os.path.join(omnibotvx8_path,filename)
                    image = pygame.transform.scale(pygame.image.load(omnibotvx8_image_path).convert_alpha(),(self.size,self.size))
                    self.omnibotvx8_images_list.append(image)
                    
        
                    
                    
            
            


            
              
        
                                    
        self.hue = random.randint(0,360)
        self.intensity = random.choice([0,1])
        self.darkness = random.uniform(0.00000000,0.90000000)
        self.saturation = random.uniform(1.0000,25.0000)
        self.health = 0
        
        
            
            
        if self.type == self.types[0]:
            self.species = random.choice(self.image_list)
            self.image = pygame.transform.flip(self.species,False,False)
            self.variant = self.image_list.index(self.species)
        
            
            
    
        elif self.type == self.types[1]:
            self.species= random.choice(self.crawler_image_list)
            self.image = pygame.transform.flip(self.species,False,False)
            self.image = saturation(tint_image(self.image,self.hue).convert_alpha(),self.saturation)
            self.variant = self.crawler_image_list.index(self.species)
            if self.intensity == 0:
                self.image = darken_image(self.image,self.darkness)
            elif self.intensity == 1:
                self.image = lighten_image(self.image,self.darkness)
        
        
        elif self.type == self.types[2]:
            self.species = random.choice(self.darkbot_image_list)
            self.image = pygame.transform.flip(self.species,False,False)
            self.variant = self.darkbot_image_list.index(self.species)
        elif self.type == self.types[3]:
            self.species = random.choice(self.detonator_images_list)
            self.image = pygame.transform.flip(self.species,False,False)
            self.variant = self.detonator_images_list.index(self.species)
            self.image = saturation(tint_image(self.image,self.hue).convert_alpha(),self.saturation)
            if self.intensity == 0:
                self.image = darken_image(self.image,self.darkness)
            elif self.intensity == 1:
                self.image = lighten_image(self.image,self.darkness)
        
        elif self.type == self.types[4]:
            self.species = random.choice(self.droid_images_list)
            self.variant = self.droid_images_list.index(self.species)
            self.image = pygame.transform.flip(self.species,False,False)
            self.image = saturation(tint_image(self.image,self.hue).convert_alpha(),self.saturation)
            if self.intensity == 0:
                self.image = darken_image(self.image,self.darkness)
            elif self.intensity == 1:
                self.image = lighten_image(self.image,self.darkness)
            
        elif self.type == self.types[5]:
            self.species = random.choice(self.float_images_list)
            self.variant = self.float_images_list.index(self.species)
            self.image = pygame.transform.flip(self.species,False,False)
            self.image = saturation(tint_image(self.image,self.hue).convert_alpha(),self.saturation)
            if self.intensity == 0:
                self.image = darken_image(self.image,self.darkness)
            elif self.intensity == 1:
                self.image = lighten_image(self.image,self.darkness)

        elif self.type == self.types[6]:
            
            self.species = random.choice(self.glacier_images_list)
            self.variant = self.glacier_images_list.index(self.species)
            
            self.image = pygame.transform.flip(self.species,False,False)
        elif self.type == self.types[7]:
            self.species = random.choice(self.guardian_images_list)
            self.variant = self.guardian_images_list.index(self.species)
            self.image = pygame.transform.flip(self.species,False,False)
            self.image = saturation(tint_image(self.image,self.hue).convert_alpha(),self.saturation)
            if self.intensity == 0:
                self.image = darken_image(self.image,self.darkness)
            elif self.intensity == 1:
                self.image = lighten_image(self.image,self.darkness)
        
        elif self.type == self.types[8]:
            self.species = random.choice(self.hover_images_list)
            self.variant = self.hover_images_list.index(self.species)
            self.image = pygame.transform.flip(self.species,False,False)
            self.image = saturation(tint_image(self.image,self.hue).convert_alpha(),self.saturation)
            if self.intensity == 0:
                self.image = darken_image(self.image,self.darkness)
            elif self.intensity == 1:
                self.image = lighten_image(self.image,self.darkness)
            
            
        elif self.type == self.types[9]:
            self.species = random.choice(self.sentryt1_images_list)
            self.variant = self.sentryt1_images_list.index(self.species)
            self.image = pygame.transform.flip(self.species,False,False)
            self.image = saturation(tint_image(self.image,self.hue).convert_alpha(),self.saturation)
            if self.intensity == 0:
                self.image = darken_image(self.image,self.darkness)
            elif self.intensity == 1:
                self.image = lighten_image(self.image,self.darkness)
        elif self.type == self.types[10]:
            self.species = random.choice(self.sentryt2_images_list)
            self.variant = self.sentryt2_images_list.index(self.species)
            self.image = pygame.transform.flip(self.species,False,False)
            self.image = saturation(tint_image(self.image,self.hue).convert_alpha(),self.saturation)
            if self.intensity == 0:
                self.image = darken_image(self.image,self.darkness)
            elif self.intensity == 1:
                self.image = lighten_image(self.image,self.darkness)
            
        elif self.type == self.types[11]:
            self.species = random.choice(self.icicles_images_list)
            self.variant = self.icicles_images_list.index(self.species)
            self.image = pygame.transform.flip(self.species,False,False)
        elif self.type == self.types[12]:
            
            self.species = random.choice(self.bound_images_list)
            self.variant = self.bound_images_list.index(self.species)
            self.image = pygame.transform.flip(self.species,False,False)
            self.image = saturation(tint_image(self.image,self.hue).convert_alpha(),self.saturation)
            if self.intensity == 0:
                self.image = darken_image(self.image,self.darkness)
            elif self.intensity == 1:
                self.image = lighten_image(self.image,self.darkness)
        elif self.type == self.types[13]:
            self.species = random.choice(self.anthro_images_list)
            self.variant = self.anthro_images_list.index(self.species)
            self.image = pygame.transform.flip(self.species,False,False)
            self.image = saturation(tint_image(self.image,self.hue).convert_alpha(),self.saturation)
            if self.intensity == 0:
                self.image = darken_image(self.image,self.darkness)
            elif self.intensity == 1:
                self.image = lighten_image(self.image,self.darkness)
        elif self.type == self.types[14]:
            self.species = random.choice(self.proto_images_list)
            self.variant = self.proto_images_list.index(self.species)
            self.image = pygame.transform.flip(self.species,False,False)
            self.image = saturation(tint_image(self.image,self.hue).convert_alpha(),self.saturation)
            if self.intensity == 0:
                self.image = darken_image(self.image,self.darkness)
            elif self.intensity == 1:
                self.image = lighten_image(self.image,self.darkness)
        elif self.type == self.types[15]:
            self.species = random.choice(self.haulbot_images_list)
            self.variant = self.haulbot_images_list.index(self.species)
            self.image = pygame.transform.flip(self.species,False,False)
            self.image = saturation(tint_image(self.image,self.hue).convert_alpha(),self.saturation)
            if self.intensity == 0:
                self.image = darken_image(self.image,self.darkness)
            elif self.intensity == 1:
                self.image = lighten_image(self.image,self.darkness)
        elif self.type == self.types[16]:
            self.species = random.choice(self.darkbotmk2_images_list)
            self.variant = self.darkbotmk2_images_list.index(self.species)
            self.image = pygame.transform.flip(self.species,False,False)
            self.image = saturation(tint_image(self.image,self.hue).convert_alpha(),self.saturation)
        elif self.type == self.types[17]:
            self.species = random.choice(self.bound2_images_list)
            self.variant = self.bound2_images_list.index(self.species)
            self.image = pygame.transform.flip(self.species,False,False)
            self.image = saturation(tint_image(self.image,self.hue).convert_alpha(),self.saturation)
            if self.intensity == 0:
                self.image = darken_image(self.image,self.darkness)
            elif self.intensity == 1:
                self.image = lighten_image(self.image,self.darkness)
        elif self.type == self.types[18]:
            self.species = random.choice(self.crystalloid_images_list)
            self.variant = self.crystalloid_images_list.index(self.species)
            self.image = pygame.transform.flip(self.species,False,False)
            self.image = saturation(tint_image(self.image,self.hue).convert_alpha(),self.saturation)
            if self.intensity == 0:
                self.image = darken_image(self.image,self.darkness)
            elif self.intensity == 1:
                self.image = lighten_image(self.image,self.darkness)
        elif self.type == self.types[19]:
            self.species = random.choice(self.dripstoneling_images_list)
            self.variant = self.dripstoneling_images_list.index(self.species)
            self.image = pygame.transform.flip(self.species,False,False)
            self.image = saturation(self.image.convert_alpha(),self.saturation)
            if self.intensity == 0:
                self.image = darken_image(self.image,self.darkness)
            elif self.intensity == 1:
                self.image = lighten_image(self.image,self.darkness)
                
        elif self.type == self.types[20] or self.type == self.types[21] or self.type == self.types[22] or self.type == self.types[23] or self.type == self.types[24]:
            self.species = 1
            self.variant = 1
            if self.type == self.types[20]:
                
                self.image = pygame.transform.scale(pygame.image.load(f'enemy images/bug_images/bug.png').convert_alpha(),(self.size,self.size))

            if self.type == self.types[21]:
                self.image = pygame.transform.scale(pygame.image.load(f'enemy images/glitch_images/glitch.png').convert_alpha(),(self.size,self.size))
                
            if self.type == self.types[22]:
                self.image = pygame.transform.scale(pygame.image.load(f'enemy images/error_images/error.png').convert_alpha(),(self.size,self.size))
            if self.type == self.types[23]:
                self.image = pygame.transform.scale(pygame.image.load(f'enemy images/critical_error_images/critical_error.png').convert_alpha(),(self.size,self.size))
                
            if self.type == self.types[24]:
                self.image = pygame.transform.scale(pygame.image.load(f'enemy images/crash_images/crash.png').convert_alpha(),(self.size,self.size))
                        
            
        elif self.type == self.types[25]:
            self.species = random.choice(self.omnibotvx1_images_list)
            self.image = pygame.transform.flip(self.species,False,False)
            self.variant = self.omnibotvx1_images_list.index(self.species)
        elif self.type == self.types[26]:
            self.species = random.choice(self.omnibotvx2_images_list)
            self.image = pygame.transform.flip(self.species,False,False)
            self.variant = self.omnibotvx2_images_list.index(self.species)
        elif self.type == self.types[27]:
            self.species = random.choice(self.omnibotvx3_images_list)
            self.image = pygame.transform.flip(self.species,False,False)
            self.variant = self.omnibotvx3_images_list.index(self.species)
        elif self.type == self.types[28]:
            self.species = random.choice(self.omnibotvx4_images_list)
            self.image = pygame.transform.flip(self.species,False,False)
            self.variant = self.omnibotvx4_images_list.index(self.species)
        elif self.type == self.types[29]:
            self.species = random.choice(self.omnibotvx5_images_list)
            self.image = pygame.transform.flip(self.species,False,False)
            self.variant = self.omnibotvx5_images_list.index(self.species)
        elif self.type == self.types[30]:
            self.species = random.choice(self.omnibotvx6_images_list)
            self.image = pygame.transform.flip(self.species,False,False)
            self.variant = self.omnibotvx6_images_list.index(self.species)
        elif self.type == self.types[31]:
            self.species = random.choice(self.omnibotvx7_images_list)
            self.image = pygame.transform.flip(self.species,False,False)
            self.variant = self.omnibotvx7_images_list.index(self.species)
        elif self.type == self.types[32]:
            self.species = random.choice(self.omnibotvx8_images_list)
            self.image = pygame.transform.flip(self.species,False,False)
            self.variant = self.omnibotvx8_images_list.index(self.species)
        elif self.type == self.types[33]:
            self.species = random.choice(self.image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),15)
            self.variant = self.image_list.index(self.species)
        elif self.type == self.types[34]:
            self.species = random.choice(self.image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),30)
            self.variant = self.image_list.index(self.species)
        elif self.type == self.types[35]:
            self.species = random.choice(self.image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),45)
            self.variant = self.image_list.index(self.species)
        elif self.type == self.types[36]:
            self.species = random.choice(self.image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),60)
            self.variant = self.image_list.index(self.species)
        elif self.type == self.types[37]:
            self.species = random.choice(self.image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),75)
            self.variant = self.image_list.index(self.species)
        elif self.type == self.types[38]:
            self.species = random.choice(self.image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),90)
            self.variant = self.image_list.index(self.species)
        elif self.type == self.types[39]:
            self.species = random.choice(self.image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),105)
            self.variant = self.image_list.index(self.species)
        elif self.type == self.types[40]:
            self.species = random.choice(self.image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),120)
            self.variant = self.image_list.index(self.species)
        elif self.type == self.types[41]:
            self.species = random.choice(self.image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),135)
            self.variant = self.image_list.index(self.species)
        elif self.type == self.types[42]:
            self.species = random.choice(self.image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),150)
            self.variant = self.image_list.index(self.species)
        elif self.type == self.types[43]:
            self.species = random.choice(self.image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),165)
            self.variant = self.image_list.index(self.species)
        elif self.type == self.types[44]:
            self.species = random.choice(self.image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),180)
            self.variant = self.image_list.index(self.species)
        elif self.type == self.types[45]:
            self.species = random.choice(self.image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),195)
            self.variant = self.image_list.index(self.species)
        elif self.type == self.types[46]:
            self.species = random.choice(self.image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),210)
            self.variant = self.image_list.index(self.species)
        elif self.type == self.types[47]:
            self.species = random.choice(self.image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),225)
            self.variant = self.image_list.index(self.species)
        elif self.type == self.types[48]:
            self.species = random.choice(self.image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),240)
            self.variant = self.image_list.index(self.species)
        elif self.type == self.types[49]:
            self.species = random.choice(self.image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),255)
            self.variant = self.image_list.index(self.species)
        elif self.type == self.types[50]:
            self.species = random.choice(self.image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),270)
            self.variant = self.image_list.index(self.species)
        elif self.type == self.types[51]:
            self.species = random.choice(self.image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),285)
            self.variant = self.image_list.index(self.species)
        elif self.type == self.types[52]:
            self.species = random.choice(self.image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),300)
            self.variant = self.image_list.index(self.species)
        elif self.type == self.types[53]:
            self.species = random.choice(self.image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),315)
            self.variant = self.image_list.index(self.species)#
        elif self.type == self.types[54]:
            self.species = random.choice(self.image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),330)
            self.variant = self.image_list.index(self.species)
        elif self.type == self.types[55]:
            self.species = random.choice(self.image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),345)
            self.variant = self.image_list.index(self.species)
            
            
            
            
        elif self.type == self.types[56]:
            self.species = random.choice(self.crawler_image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),15)
            self.variant = self.crawler_image_list.index(self.species)
        elif self.type == self.types[57]:
            self.species = random.choice(self.crawler_image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),30)
            self.variant = self.crawler_image_list.index(self.species)
        elif self.type == self.types[58]:
            self.species = random.choice(self.crawler_image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),45)
            self.variant = self.crawler_image_list.index(self.species)
        elif self.type == self.types[59]:
            self.species = random.choice(self.crawler_image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),60)
            self.variant = self.crawler_image_list.index(self.species)
        elif self.type == self.types[60]:
            self.species = random.choice(self.crawler_image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),75)
            self.variant = self.crawler_image_list.index(self.species)
        elif self.type == self.types[61]:
            self.species = random.choice(self.crawler_image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),90)
            self.variant = self.crawler_image_list.index(self.species)
        elif self.type == self.types[62]:
            self.species = random.choice(self.crawler_image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),105)
            self.variant = self.crawler_image_list.index(self.species)
        elif self.type == self.types[63]:
            self.species = random.choice(self.crawler_image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),120)
            self.variant = self.crawler_image_list.index(self.species)
        elif self.type == self.types[64]:
            self.species = random.choice(self.crawler_image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),135)
            self.variant = self.crawler_image_list.index(self.species)
        elif self.type == self.types[65]:
            self.species = random.choice(self.crawler_image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),150)
            self.variant = self.crawler_image_list.index(self.species)
        elif self.type == self.types[66]:
            self.species = random.choice(self.crawler_image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),165)
            self.variant = self.crawler_image_list.index(self.species)
        elif self.type == self.types[67]:
            self.species = random.choice(self.crawler_image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),180)
            self.variant = self.crawler_image_list.index(self.species)
        elif self.type == self.types[68]:
            self.species = random.choice(self.crawler_image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),195)
            self.variant = self.crawler_image_list.index(self.species)
        elif self.type == self.types[69]:
            self.species = random.choice(self.crawler_image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),210)
            self.variant = self.crawler_image_list.index(self.species)
        elif self.type == self.types[70]:
            self.species = random.choice(self.crawler_image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),225)
            self.variant = self.crawler_image_list.index(self.species)
        elif self.type == self.types[71]:
            self.species = random.choice(self.crawler_image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),240)
            self.variant = self.crawler_image_list.index(self.species)
        elif self.type == self.types[72]:
            self.species = random.choice(self.crawler_image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),255)
            self.variant = self.crawler_image_list.index(self.species)
        elif self.type == self.types[73]:
            self.species = random.choice(self.crawler_image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),270)
            self.variant = self.crawler_image_list.index(self.species)
        elif self.type == self.types[74]:
            self.species = random.choice(self.crawler_image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),285)
            self.variant = self.crawler_image_list.index(self.species)
        elif self.type == self.types[75]:
            self.species = random.choice(self.crawler_image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),300)
            self.variant = self.crawler_image_list.index(self.species)
        elif self.type == self.types[76]:
            self.species = random.choice(self.crawler_image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),315)
            self.variant = self.crawler_image_list.index(self.species)#
        elif self.type == self.types[77]:
            self.species = random.choice(self.crawler_image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),330)
            self.variant = self.crawler_image_list.index(self.species)
        elif self.type == self.types[78]:
            self.species = random.choice(self.crawler_image_list)
            self.image = tint_image(pygame.transform.flip(self.species,False,False),345)
            self.variant = self.crawler_image_list.index(self.species)

        
            
            
        # Add this right before the problematic line
        if self.image is None:
            print(f"ERROR: No image set for type: {self.type}")
            print(f"Available types: {self.types}")
            # Set a fallback image for debugging
            
            
        self.rect = self.image.get_rect(center=(x,y))
        
                


      
        if self.image == None:
            print('CRITICAL_ERROR_001: ENEMY_IMAGE IS NONE: ALL SYSTEMS OFFLINE')
            print(self.image)
            
        
        
        self.mutation_text = None
        self.mutation_text_parts = []
        self.mutations_string = ''
      
   
            
        if self.mutated :
            
            self.mutation_text_parts = []
            if self.health_mutated:
                self.mutation_text_parts.append(self.health_mutation[0])
            if self.deathsplit_mutated:
                self.mutation_text_parts.append(self.deathsplit_mutation)
            if self.speed_mutated == True:
                self.mutation_text_parts.append(self.speed_mutation)
                    

            self.font = pygame.font.SysFont('Arial Narrow', 25)
            #
            if self.health_mutated == True:
                self.health_mutation_index = self.health_mutations.index(self.health_mutation)
                self.image = tint_image(self.image,(self.health_mutation_index+1)*10)
            if self.deathsplit_mutated == True:
                self.deathsplit_mutation_index = self.deathsplit_mutations.index(self.deathsplit_mutation)
                self.image = tint_image(self.image,(self.deathsplit_mutation_index+1)*20)
            
    
            
            if self.mutation_text_parts:
                self.mutations_string = ''.join(self.mutation_text_parts)
                print(self.mutations_string)
                
                self.mutation_text = self.font.render(self.mutations_string,True,pygame.Color('red'))
        
                
                
            
            x2 = self.image.get_width() - self.mutation_text.get_width() +1
                
            y2 = self.image.get_height() - self.mutation_text.get_height() + 0
                
    
            
            
        
            self.image.blit(self.mutation_text,(x2,y2))
        if self.rare == True and self.rarity != None :
            self.font = pygame.font.SysFont('Segoe UI Symbol', 9)
            self.colortext = random.choice(self.colour_list)
            if self.colortext in colordict.THECOLORS.keys():
                self.rarity_text = self.font.render(str(self.rare_level) ,True,pygame.Color(self.colortext))
            elif self.colortext in mcolors.XKCD_COLORS.keys():
                self.rarity_text = self.font.render(str(self.rare_level) ,True,pygame.Color(mcolors.XKCD_COLORS[self.colortext]))
            elif self.colortext in mcolors.CSS4_COLORS.keys():
                self.rarity_text = self.font.render(str(self.rare_level) ,True,pygame.Color(mcolors.CSS4_COLORS[self.colortext]))
            elif self.colortext in colornames._colors.keys():
                self.rarity_text = self.font.render(str(self.rare_level) ,True,pygame.Color(colornames._colors[self.colortext]))
            
                
            
            x2 = 0
            
            y2 = self.image.get_height() - self.rarity_text.get_height() +3
            self.image.blit(self.rarity_text,(x2,y2))
        else:
            pass
    
        if self.mineral_mutation == True :
            self.font = pygame.font.SysFont('Arial Narrow', 8)
        
            
            if self.colortext2 in colordict.THECOLORS.keys():
                self.mineralmutationtext = self.font.render(str(self.mineral_name) ,True,pygame.Color(self.colortext2)
                                                            )
    
                
            elif self.colortext2 in mcolors.XKCD_COLORS.keys():
                self.mineralmutationtext = self.font.render(str(self.mineral_name) ,True,pygame.Color(mcolors.XKCD_COLORS[self.colortext2]))
        
            elif self.colortext2 in mcolors.CSS4_COLORS.keys():
                self.mineralmutationtext = self.font.render(str(self.mineral_name) ,True,pygame.Color(mcolors.CSS4_COLORS[self.colortext2]))
        
            elif self.colortext2 in colornames._colors.keys():
                self.mineralmutationtext = self.font.render(str(self.mineral_name) ,True,pygame.Color(colornames._colors[self.colortext2]))
            
                
                
            
            x2 = 0
            
            y2 = -1
            self.image.blit(self.mineralmutationtext,(x2,y2))
            self.image = lighten_image(self.image,0.3)
            
            
        else:
            pass
        if self.star_mutation == True:
            self.font = pygame.font.SysFont('Segoe UI Symbol', 8)
            if self.star_colortext in colordict.THECOLORS.keys():
                self.star_colortext = pygame.Color(self.star_colortext)
                                                            
    
                
            elif self.star_colortext in mcolors.XKCD_COLORS.keys():
                self.star_colortext = pygame.Color(mcolors.XKCD_COLORS[self.star_colortext])
        
            elif self.star_colortext in mcolors.CSS4_COLORS.keys():
                self.star_colortext = pygame.Color(mcolors.CSS4_COLORS[self.star_colortext])
        
            elif self.star_colortext in colornames._colors.keys():
                self.star_colortext = pygame.Color(colornames._colors[self.star_colortext])
            self.starmutationtext = self.font.render(f'{self.star_text}',True,self.star_colortext)
            x2 = 0
            y2 = 1
            self.image.blit(self.starmutationtext,(x2,y2))
        else:
            pass
        if self.small_mutated == True:
            self.font = pygame.font.SysFont('Segoe UI Symbol', 8)
            if self.small_colortext in colordict.THECOLORS.keys():
                self.small_colortext = pygame.Color(self.small_colortext)
                                                            
    
                
            elif self.small_colortext in mcolors.XKCD_COLORS.keys():
                self.small_colortext = pygame.Color(mcolors.XKCD_COLORS[self.small_colortext])
        
            elif self.small_colortext in mcolors.CSS4_COLORS.keys():
                self.small_colortext = pygame.Color(mcolors.CSS4_COLORS[self.small_colortext])
        
            elif self.small_colortext in colornames._colors.keys():
                self.small_colortext = pygame.Color(colornames._colors[self.small_colortext])
            self.smallmutationstext = self.font.render(f'{self.small_mutations_text}',True,self.small_colortext)
            x2 = 0
            y2 = 7
            self.image.blit(self.smallmutationstext,(x2,y2))
            
    
            
        else:
            pass
        
        if self.variant_mutated == True:
            self.font = pygame.font.SysFont('Arial', 8)
            if self.variant_colortext in colordict.THECOLORS.keys():
                self.variant_colortext = pygame.Color(self.variant_colortext)
                                                            
    
                
            elif self.variant_colortext in mcolors.XKCD_COLORS.keys():
                self.variant_colortext = pygame.Color(mcolors.XKCD_COLORS[self.variant_colortext])
        
            elif self.variant_colortext in mcolors.CSS4_COLORS.keys():
                self.variant_colortext = pygame.Color(mcolors.CSS4_COLORS[self.variant_colortext])
        
            elif self.variant_colortext in colornames._colors.keys():
                self.variant_colortext = pygame.Color(colornames._colors[self.variant_colortext])
            self.variantmutationtext = self.font.render(f'{self.mutation_variant_text}',True,self.variant_colortext)
            x2 = 0
            y2 = -1.8
            self.image.blit(self.variantmutationtext,(x2,y2))
        else:
            pass
   
            
            
            
                
        
            
        
            
            
        if  self.type == self.types[0] or self.type == self.types[33] or self.type == self.types[34] or self.type == self.types[35] or  self.type == self.types[36] or self.type == self.types[37] or self.type == self.types[37] or self.type == self.types[38]or self.type == self.types[39] or self.type == self.types[40]  or self.type == self.types[41]  or self.type == self.types[42]  or self.type == self.types[43] or self.type == self.types[44] or self.type == self.types[45] or self.type == self.types[46] or self.type == self.types[47]or self.type == self.types[48] or self.type == self.types[49]or self.type == self.types[50]or self.type == self.types[51]or self.type == self.types[52]or self.type == self.types[53]or self.type == self.types[54]or self.type == self.types[55]:
            self.speed = random.randint(1,3)
        elif self.type == self.types[1] or self.type == self.types[56] or self.type == self.types[57] or self.type == self.types[58] or  self.type == self.types[59] or self.type == self.types[60] or self.type == self.types[61] or self.type == self.types[62]or self.type == self.types[63] or self.type == self.types[64]  or self.type == self.types[65]  or self.type == self.types[66]  or self.type == self.types[67] or self.type == self.types[68] or self.type == self.types[69] or self.type == self.types[70] or self.type == self.types[71]or self.type == self.types[72] or self.type == self.types[73]or self.type == self.types[74]or self.type == self.types[75]or self.type == self.types[76]or self.type == self.types[77]or self.type == self.types[78]:
            self.speed = random.randint(1,2)
        elif self.type == self.types[2]:
            self.speed = random.randint(7,10)
        elif self.type == self.types[3]:
            self.speed = 1
        elif self.type == self.types[4]:
            self.speed = 1
        elif self.type == self.types[5]:
            self.speed = 2
        elif self.type == self.types[6]:
            self.speed = 3.5
        elif self.type == self.types[7]:
            self.speed = 1
        elif self.type == self.types[8]:
            self.speed = 2.5
        elif self.type == self.types[9]:
            self.speed = 5
        elif self.type == self.types[10]:
            self.speed = 6
        elif self.type == self.types[11]:
            self.speed = 4
        elif self.type == self.types[12]:
            self.speed = random.randint(1,3)
        elif self.type == self.types[13]:
            self.speed = random.randint(1,5)
        elif self.type == self.types[14]:
            self.speed = random.randint(3,7)
        elif self.type == self.types[15]:
            self.speed = 1
        elif self.type == self.types[16]:
            self.speed = random.randint(9,13)
        elif self.type == self.types[17]:
            self.speed = random.randint(3,5)
        elif self.type == self.types[18]:
            self.speed = random.randint(2,6)
        elif self.type == self.types[19]:
            self.speed = random.uniform(1.000,3.000)
        elif self.type == self.types[20] or self.type == self.types[21]:
            self.speed = random.uniform(0.1000,0.3000)
            self.speed_mutated = None
            
        elif self.type == self.types[24]:
            self.speed = 5
        elif self.type == self.types[25] or self.type == self.types[26] or self.type == self.types[27] or self.type == self.types[28] or self.type == self.types[29] or self.type == self.types[30] or self.type == self.types[31] or self.type == self.types[32]:
            self.speed = 2
            
        
            
        
        
        if self.type != self.types[20] and self.type != self.types[21] and self.type != self.types[22] and self.type != self.types[23] :
            
            
            if self.speed_mutated == True:
                self.speed = self.speed*(2+((self.speed_mutations.index(self.speed_mutation)+1)*0.1))
        else:
            self.speed_mutated = None
            self.speed_mutation = None
            
            self.speed = random.uniform(0.1000,0.3000)
            
                
         
        
            #####################################################
         
     
        
        if self.type == self.types[0] :
            dmgvar1 = self.types.index(self.type) + self.image_list.index(self.species) + 1.5 
        elif self.type == self.types[1]:
            dmgvar1 = self.types.index(self.type) + self.crawler_image_list.index(self.species)*self.hue*0.05 + 1.5
        elif self.type == self.types[2]:
            dmgvar1 = self.types.index(self.type) + self.darkbot_image_list.index(self.species) + 1.5
        elif self.type == self.types[3]:
            #dmgvar1 = self.types.index(self.type) + self.detonator_images_list.index(self.species)*self.hue*0.05 + 1.5
            dmgvar1 = 100
        elif self.type == self.types[4]:
            dmgvar1 = self.types.index(self.type) + self.droid_images_list.index(self.species)*self.hue*0.05 + 1.5
        elif self.type == self.types[5]:
            dmgvar1 = self.types.index(self.type) + self.float_images_list.index(self.species)*self.hue*0.05 + 1.5
        elif self.type == self.types[6]:
            dmgvar1 = self.types.index(self.type) + self.glacier_images_list.index(self.species) + 1.5
        elif self.type == self.types[7]:
            dmgvar1 = self.types.index(self.type) + self.guardian_images_list.index(self.species)*self.hue*0.05 + 1.5
        elif self.type == self.types[8]:
            dmgvar1 = self.types.index(self.type) + self.hover_images_list.index(self.species)*self.hue*0.05 + 1.5
        elif self.type == self.types[9]:
            dmgvar1 = self.types.index(self.type) + self.sentryt1_images_list.index(self.species)*self.hue*0.05 + 1.5
        elif self.type == self.types[10]:
            dmgvar1 = self.types.index(self.type) + self.sentryt2_images_list.index(self.species)*self.hue*0.05 + 1.5
        elif self.type == self.types[11]:
            dmgvar1 = self.types.index(self.type) + self.icicles_images_list.index(self.species) + 1.5
        elif self.type == self.types[12]:
            dmgvar1 = self.types.index(self.type) + self.bound_images_list.index(self.species)*self.hue*0.05 + 1.5
        elif self.type == self.types[13]:
            dmgvar1 = self.types.index(self.type) + self.anthro_images_list.index(self.species)*self.hue*0.05 + 1.5
        elif self.type == self.types[14]:
            dmgvar1 = self.types.index(self.type) + self.proto_images_list.index(self.species)*self.hue*0.05 + 1.5
        elif self.type == self.types[15]:
            dmgvar1 = self.types.index(self.type) + self.haulbot_images_list.index(self.species)*self.hue*0.05 + 1.5
        elif self.type == self.types[16]:
            dmgvar1 = self.types.index(self.type) + self.darkbotmk2_images_list.index(self.species)*self.hue*0.05 + 1.5
        elif self.type == self.types[17]:
            dmgvar1 = self.types.index(self.type) + self.bound2_images_list.index(self.species)*self.hue*0.05 + 1.5
        elif self.type == self.types[18]:
            dmgvar1 = self.types.index(self.type) + self.crystalloid_images_list.index(self.species)*self.hue*0.05 + 1.5
        elif self.type == self.types[19]:
            dmgvar1 = self.types.index(self.type) + self.dripstoneling_images_list.index(self.species)*3
        elif self.type == self.types[20] or self.type == self.types[21] or self.type == self.types[22] or self.type ==  self.types[23] or self.type == self.types[24]:
            dmgvar1 = 1
        elif self.type == self.types[25]:
            dmgvar1 = self.types.index(self.type) + self.omnibotvx1_images_list.index(self.species)*3
        elif self.type == self.types[26]:
            dmgvar1 = self.types.index(self.type) + self.omnibotvx2_images_list.index(self.species)*3
        elif self.type == self.types[27]:
            dmgvar1 = self.types.index(self.type) + self.omnibotvx3_images_list.index(self.species)*3
        elif self.type == self.types[28]:
            dmgvar1 = self.types.index(self.type) + self.omnibotvx4_images_list.index(self.species)*3
        elif self.type == self.types[29]:
            dmgvar1 = self.types.index(self.type) + self.omnibotvx5_images_list.index(self.species)*3
        elif self.type == self.types[30]:
            dmgvar1 = self.types.index(self.type) + self.omnibotvx6_images_list.index(self.species)*3
        elif self.type == self.types[31]:
            dmgvar1 = self.types.index(self.type) + self.omnibotvx7_images_list.index(self.species)*3
        elif self.type == self.types[32]:
            dmgvar1 = self.types.index(self.type) + self.omnibotvx8_images_list.index(self.species)*3
        elif  self.type == self.types[33] or self.type == self.types[34] or self.type == self.types[35] or  self.type == self.types[36] or self.type == self.types[37] or self.type == self.types[37] or self.type == self.types[38]or self.type == self.types[39] or self.type == self.types[40]  or self.type == self.types[41]  or self.type == self.types[42]  or self.type == self.types[43] or self.type == self.types[44] or self.type == self.types[45] or self.type == self.types[46] or self.type == self.types[47]or self.type == self.types[48] or self.type == self.types[49]or self.type == self.types[50]or self.type == self.types[51]or self.type == self.types[52]or self.type == self.types[53]or self.type == self.types[54]or self.type == self.types[55]:
            dmgvar1 = (self.types.index(self.type) + self.image_list.index(self.species) + 1.5 )*500
        elif self.type == self.types[56] or self.type == self.types[57] or self.type == self.types[58] or  self.type == self.types[59] or self.type == self.types[60] or self.type == self.types[61] or self.type == self.types[62]or self.type == self.types[63] or self.type == self.types[64]  or self.type == self.types[65]  or self.type == self.types[66]  or self.type == self.types[67] or self.type == self.types[68] or self.type == self.types[69] or self.type == self.types[70] or self.type == self.types[71]or self.type == self.types[72] or self.type == self.types[73]or self.type == self.types[74]or self.type == self.types[75]or self.type == self.types[76]or self.type == self.types[77]or self.type == self.types[78]:
            dmgvar1 = self.types.index(self.type) + self.crawler_image_list.index(self.species)*self.hue*0.05 + 1.5
            
        
        
        
        
     
        
     

        if self.type in self.types:
            if self.health_mutated == False:
                if self.type != self.types[3] or self.type != self.types[20]:
                    self.health = (dmgvar1*self.size/dmgvar1)*self.types.index(self.type)
                elif self.type == self.types[3]:
                    self.health = dmgvar1
                elif self.type == self.types[20]:
                    self.health = 0.00000000000001
            elif self.health_mutated == True :
                if self.health_mutation == self.health_mutations[0]:
                    self.health = dmgvar1*self.size/dmgvar1*6
                    self.health = self.health*0.005
                if self.health_mutation == self.health_mutations[1]:
                    self.health = dmgvar1*self.size/dmgvar1*7
                    self.health = self.health*0.005
                if self.health_mutation == self.health_mutations[2]:
                    self.health = dmgvar1*self.size/dmgvar1*8
                    self.health = self.health*0.005
                if self.health_mutation == self.health_mutations[3]:
                    self.health = dmgvar1*self.size/dmgvar1*9
                    self.health = self.health*0.005
                if self.health_mutation == self.health_mutations[4]:
                    self.health = dmgvar1*self.size/dmgvar1*10
                    self.health = self.health*0.005
                if self.health_mutation == self.health_mutations[5]:
                    self.health = dmgvar1*self.size/dmgvar1*11
                    self.health = self.health*0.005
                if self.health_mutation == self.health_mutations[6]:
                    self.health = dmgvar1*self.size/dmgvar1*12
                    self.health = self.health*0.005
                if self.health_mutation == self.health_mutations[7]:
                    self.health = dmgvar1*self.size/dmgvar1*13
                    self.health = self.health*0.005
                if self.health_mutation == self.health_mutations[8]:
                    self.health = dmgvar1*self.size/dmgvar1*14
                    self.health = self.health*0.005
                if self.health_mutation == self.health_mutations[9]:
                    self.health = dmgvar1*self.size/dmgvar1*15
                    self.health = self.health*0.005
                if self.health_mutation == self.health_mutations[10]:
                    self.health = dmgvar1*self.size/dmgvar1*16
                    self.health = self.health*0.005
                if self.health_mutation == self.health_mutations[11]:
                    self.health = dmgvar1*self.size/dmgvar1*17
                    self.health = self.health*0.005
                if self.health_mutation == self.health_mutations[12]:
                    self.health = dmgvar1*self.size/dmgvar1*18
                    self.health = self.health*0.005
                if self.health_mutation == self.health_mutations[13]:
                    self.health = dmgvar1*self.size/dmgvar1*19
                    self.health = self.health*0.005
                if self.health_mutation == self.health_mutations[14]:
                    self.health = dmgvar1*self.size/dmgvar1*20
                    self.health = self.health*0.005
                if self.health_mutation == self.health_mutations[15]:
                    self.health = dmgvar1*self.size/dmgvar1*21
                    self.health = self.health*0.005
                if self.health_mutation == self.health_mutations[16]:
                    self.health = dmgvar1*self.size/dmgvar1*22
                    self.health = self.health*0.005
                if self.health_mutation == self.health_mutations[17]:
                    self.health = dmgvar1*self.size/dmgvar1*23
                    self.health = self.health*0.005
                if self.health_mutation == self.health_mutations[18]:
                    self.health = dmgvar1*self.size/dmgvar1*24
                    self.health = self.health*0.005
                if self.health_mutation == self.health_mutations[19]:
                    self.health = dmgvar1*self.size/dmgvar1*25
                    self.health = self.health*0.005
                if self.health_mutation == self.health_mutations[20]:
                    self.health = dmgvar1*self.size/dmgvar1*26
                    self.health = self.health*0.005
                if self.health_mutation == self.health_mutations[21]:
                    self.health = dmgvar1*self.size/dmgvar1*27
                    self.health = self.health*0.005
                if self.health_mutation == self.health_mutations[22]:
                    self.health = dmgvar1*self.size/dmgvar1*28
                    self.health = self.health*0.005
                if self.health_mutation == self.health_mutations[23]:
                    self.health = dmgvar1*self.size/dmgvar1*29
                    self.health = self.health*0.005
                
            if self.deathsplit_mutated == True:
                self.split_num = self.deathsplit_mutations.index(self.deathsplit_mutation ) +1
            if self.mineral_time_periods_mutation == True:
                self.health = (self.health + (self.mineral_time_periods.index(self.mineral_time_period)/10))/1000
            if self.small_mutated == True:
                self.health = self.health*(float(f'0.{self.small_health}'))
                
       
                
        

            
        self.timer = 100
        self.collided = False
        self.targetlocked = False
        self.pos_x = player.rect.centerx + random.randint(10,30)
        self.pos_y = player.rect.centery + random.randint(10,30)
        
  
        
        

   
        
        #self.weapons_chance = random.randint(1,10)
        #if self.weapons_chance == 5:
            #self.equip_weapon = True
            

            
            
      
    
        self.march_direct_x = None
        self.march_direct_y = None

        if self.march_x == 'random':
            
            
            self.march_direct_x = random.uniform(-5,5)
        elif self.march_y != 'random' or self.march_y != None:
            self.march_direct_x = self.march_x
        if self.march_y == 'random':
            
        
            self.march_direct_y = random.uniform(-5,5)
        elif self.march_y != 'random' or self.march_y != None:
            self.march_direct_y = self.march_y
        if self.march_x == None:
            self.march_direct_x = None
        if self.march_y == None:
            self.march_direct_y = None
        
    

    def update(self):

    
        global score
        if self.marcher == False:
            
            if self.type in self.types:
            
                if self.rect.x > player.rect.x:
                    self.flipped = 0
                    self.rect.x -= self.speed
                if self.rect.x < player.rect.x:
                    self.flipped = 1
                    self.rect.x += self.speed
                if self.rect.y > player.rect.y:
                    self.rect.y -= self.speed
                if self.rect.y < player.rect.y:
                    self.rect.y += self.speed
                if self.rect.right > SCREEN_WIDTH:
                    self.rect.right = SCREEN_WIDTH
                elif self.rect.left < 0:
                    self.rect.left = 0
        else:
            if self.march_x != None or self.march_y != None:
                self.rect.x += self.march_direct_x
                self.rect.y += self.march_direct_y
                if self.rect.x > SCREEN_WIDTH or self.rect.x < -30 or self.rect.y > SCREEN_HEIGHT or self.rect.y < -30:
                    self.kill()
                
            
            
                
                
            if self.type == self.types[3]:
                if self.collided == True:
            
                
                    
                    self.image = pygame.transform.scale(pygame.image.load(       
                        f'explosion.WebP'
                        ).convert_alpha(),(100,100))
                    self.speed = 0
                    
                    self.health -= 5           
                    if self.health <= 0:
                        
                        self.kill()
                        
            if self.type == self.types[21] or self.type == self.types[22]:
                self.health -= 0.01
                
                if self.health <= 0:
                    self.kill()
                        
            
                    
                    
              
                  
       
            
                
            
            

     
        
            
    def hit(self):
        
        self.critical = random.randint(1,50)
        if self.critical<10:
            
            if bullet.direction == 0:
                self.rect.x += self.image.get_width()*2
            elif bullet.direction == 1:
                self.rect.x -= self.image.get_width()*2
                
            
                
        
                
            
class Boss_projectile(pygame.sprite.Sprite):
    def __init__(self,x,y,hue):
        super().__init__()
        self.size = random.randint(10,100)
        global bullet_images
        self.types = ['regular','landmine','homing','whiz']
        self.chance = random.randint(-4,10)
        self.type = None
        if self.chance > 7:
            self.type = self.types[1]
        elif self.chance <7 and self.chance > 0:
            self.type = self.types[0]
        elif self.chance == 7:
            self.type = self.types[2]
        elif self.chance < 0:
            self.type = self.types[3]
        
        
           
        self.state = False
        self.hue = hue
        self.mode = None
        self.default_size = 30
        self.size = self.default_size 
        if self.state == False:
            image = random.choice(bullet_images)
            self.image = tint_image(pygame.transform.scale(image.convert_alpha(),(self.size,self.size)),self.hue)
            self.rect = self.image.get_rect(center = (x,y))
       
                
            self.index = bullet_images.index(image)
        
                
                
            self.speed = random.randint(1,5)
            
        self.direction = None#
        self.objective = None
        if self.type == self.types[0]:
            
            if boss.rect.x < player.rect.x:
                self.direction = 0
            elif boss.rect.x > player.rect.x:
                self.direction = 1
        self.target_x = random.randint(0,SCREEN_WIDTH)
        self.target_y = random.randint(0,SCREEN_HEIGHT)
       
        
    def new_target(self):
        if self.type == self.types[3]:
            self.target_x = random.randint(0,SCREEN_WIDTH)
            self.target_y = random.randint(0,SCREEN_HEIGHT)
            
    
    
            
    
            
                    
        
                

    
             
        
            
    
    def update(self):
        
        if self.type == self.types[0]:
            
        
        
        
  
            if self.direction == 1:
                
                self.rect.x -= self.speed
            elif self.direction == 0:
                self.rect.x += self.speed
            if self.rect.left <= -30:
                self.kill()
        elif self.type == self.types[1]:
            self.speed = 0
        elif self.type == self.types[2]:
            
            
    
            if self.rect.x > player.rect.x:
                self.flipped = 0
                self.rect.x -= self.speed
            if self.rect.x < player.rect.x:
                self.flipped = 1
                self.rect.x += self.speed
            if self.rect.y > player.rect.y:
                self.rect.y -= self.speed
            if self.rect.y < player.rect.y:
                self.rect.y += self.speed
            if self.rect.right > SCREEN_WIDTH:
                self.rect.right = SCREEN_WIDTH
            elif self.rect.left < 0:
                self.rect.left = 0
        elif self.type == self.types[3]:
            
            
            if self.rect.x > self.target_x:
                self.flipped = 0
                self.rect.x -= self.speed
            if self.rect.x < self.target_x:
                self.flipped = 1
                self.rect.x += self.speed
            if self.rect.y > self.target_y:
                self.rect.y -= self.speed
            if self.rect.y < self.target_y:
                self.rect.y += self.speed
            if self.rect.x == self.target_x and self.rect.y == self.target_y:
                self.objective = True
                if self.objective == True:
                    self.new_target()
                    
                self.objective = False
        
        
            
            
                
    def draw(self,surface):
        surface.blit(self.image,self.rect)
class Pet_Hatched(pygame.sprite.Sprite):
    def __init__(self,x,y):
        super().__init__(
            
        )
        self.egg_size = random.randint(20,50)
        self.egg_paths = ['pet_images/pets/p1','pet_images/pets/p2','pet_images/pets/p3','pet_images/pets/p4','pet_images/pets/p5',
                          'pet_images/pets/p6','pet_images/pets/p7','pet_images/pets/p8','pet_images/pets/p9','pet_images/pets/p10','pet_images/pets/p11',
                          'pet_images/pets/p12','pet_images/pets/p13','pet_images/pets/p14','pet_images/pets/p15']
        self.egg_image_list = [
            
                
        ]
        
        self.brightness = random.randint(0,1)
        
        self.stars_types = stars_types
        self.star_mutation = False
        self.mutations = []
        self.mineral_mutation = False
        self.mineral_mutation_type = 0
        self.mineral_name = 0
       
        
        self.mineral_mutation_chance = random.randint(1,2)
        self.star_mutation_chance = random.randint(1,3)
        #self.minerals_list:7982
        #self.minerals_names_list:7958
        #self.colour_list:3328
        #self.minerals_colors_list:3216  
        self.colour_list = colors_list
        self.small_mutations = alchemical_symbols
        self.small_mutations_chance = random.randint(1,5)
        #self.small_mutations_chance = 1
        self.small_mutations_text = f''
        self.small_mutated = False
        self.small_colortext = f'None'
        self.small_health = 0
        
        
        self.colortext = f'None'
        self.colortext2 = f'None'
        self.colorname = 0
        self.mineral_name_true = 0
        self.minerals_list = minerals_mutations_list
        self.minerals_names_list = short_mineral_names
        self.minerals_colors_list = short_color_names
        self.star_text = 0
        self.star_colortext = 0
        self.star_strength = 0
        self.minerals_locations_mutation_chance = 0
        self.mineral_location = 0
        self.mineral_long_location = 0
        
      
        self.mineral_time_periods_mutation_true = 0
        self.mineral_time_periods_mutation = 0
        self.mineral_time_period =  0
        self.long_mineral_time_period = 0
        self.speed_mutation = 0
        self.speed_mutation_chance = random.randint(1,5)
        self.speed_mutated = False
      
        
        self.mineral_locations = list(locations_list)
        self.short_mineral_locations = list(short_locations_list)
        self.mineral_time_periods = list(short_time_periods)
        self.long_mineral_time_periods = list(time_periods)
        


        
        
        if self.mineral_mutation_chance == 1:
            self.mutated = True
            self.mineral_mutation = True
           
            self.mineral_mutation_type = random.choice(self.minerals_list)
            
            
            self.mineral_name = self.minerals_names_list[self.minerals_list.index(self.mineral_mutation_type)-1]
            self.random_color = random.choice(self.minerals_colors_list)
            self.colortext2 = self.colour_list[self.minerals_colors_list.index(self.random_color)]
             
            self.colorname = self.minerals_colors_list[self.minerals_colors_list.index(self.random_color)-1]
            self.mineral_full_name = self.minerals_list[self.minerals_names_list.index(self.mineral_name)-1                            ]
            self.mineral_name_true = self.minerals_list[self.minerals_names_list.index(self.mineral_name)-1                            ]
            self.full_color_name = self.colour_list[self.minerals_colors_list.index(self.colorname)]
            self.mineral_name = f'{self.colorname}-{self.mineral_name}'
            self.mineral_full_name = f'{self.full_color_name}-{self.mineral_full_name}'
            self.mineral_time_periods_mutation_true = random.randint(1,5)
            self.minerals_locations_mutation_chance = random.randint(1,3)
            if self.mineral_time_periods_mutation_true == 5 :
                self.mineral_name = self.minerals_names_list[self.minerals_list.index(self.mineral_mutation_type)-1]
                self.random_color = random.choice(self.minerals_colors_list)
                self.colortext2 = self.colour_list[self.minerals_colors_list.index(self.random_color)]
                
                self.colorname = self.minerals_colors_list[self.minerals_colors_list.index(self.random_color)-1]
                self.mineral_full_name = self.minerals_list[self.minerals_names_list.index(self.mineral_name)-1]
                self.mineral_name_true = self.minerals_list[self.minerals_names_list.index(self.mineral_name)-1                            ]
                self.full_color_name = self.colour_list[self.minerals_colors_list.index(self.colorname)]
                self.mineral_time_periods_mutation = True
                self.mineral_time_period = random.choice(self.mineral_time_periods)
                self.long_mineral_time_period = self.long_mineral_time_periods[self.mineral_time_periods.index(self.mineral_time_period)]
                self.mineral_name = f'{self.mineral_time_period}-{self.colorname}-{self.mineral_name}'
              
                
            if self.minerals_locations_mutation_chance == 1:
                self.mineral_name = self.minerals_names_list[self.minerals_list.index(self.mineral_mutation_type)-1]
                self.random_color = random.choice(self.minerals_colors_list)
                self.colortext2 = self.colour_list[self.minerals_colors_list.index(self.random_color)]
                self.mineral_location = random.choice(self.short_mineral_locations)
                self.mineral_long_location = self.mineral_locations[self.short_mineral_locations.index(self.mineral_location)]
                self.mineral_name = f'{self.mineral_location}-{self.colorname}-{self.mineral_name}'
               
  
                
                
            
        self.status = None
            

            
        self.rarity_chance =0
        self.rarity = 0
        self.variants = variants
        self.variants2 = variants2
        self.tiers_final = tiers_final
        self.tiers_final2 = tiers_final
            
            
            

        
        
            
            
            
        self.mutated = None
        self.mutation_type = 0
            
        self.mutations = []
        self.rare = 0
        self.rare_level = None
        self.variants2_level = None
        self.variants_level = None
        self.tiers_final_level = None
        self.tiers_final_level2 = None
        self.rare_status = random.randint(1,2)
        if self.rare_status == 1:
            self.rare = True
        else:
            self.rare = False
            
        if self.rare == True:
        
      
            self.rarity_chance = random.randint(1,500)
            
            if self.rarity_chance < 400:
                
                self.status = 'tier1'
                self.variants2_level = self.variants2[random.randint(0,12)]
                self.tiers_final_level2 = random.choice(self.tiers_final2)
                self.variants_level = self.variants[random.randint(0,12)]
                self.tiers_final_level = random.choice(self.tiers_final)
                self.colortext = random.choice(self.colour_list)
            
                self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                
                self.rarity_chance = random.randint(400,800)
                if self.rarity_chance < 700 and self.rarity_chance >= 400:
                    
                    self.status = 'tier2'
                    
                    self.variants2_level = self.variants2[random.randint(13,26)]
                    self.tiers_final_level2 = random.choice(self.tiers_final2)
                    self.variants_level = self.variants[random.randint(13,26)]
                    self.tiers_final_level = random.choice(self.tiers_final)
                    self.colortext = random.choice(self.colour_list)
                
                    self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                    self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                    
                    self.rarity_chance = random.randint(800,1100)
                    if self.rarity_chance < 1000 and self.rarity_chance >= 700:
                        
                        self.status = 'tier3'
                        self.variants2_level = self.variants2[random.randint(27,40)]
                        self.tiers_final_level2 = random.choice(self.tiers_final2)
                        self.variants_level = self.variants[random.randint(27,40)]
                        self.tiers_final_level = random.choice(self.tiers_final)
                        self.colortext = random.choice(self.colour_list)
                    
                        self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                        self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                    
                        self.rarity_chance = random.randint(1000,1400)
                        if self.rarity_chance <1300 and self.rarity_chance >= 1000:
                        
                            
                            self.status = 'tier4'
                            self.variants2_level = self.variants2[random.randint(41,54)]
                            self.tiers_final_level2 = random.choice(self.tiers_final2)
                            self.variants_level = self.variants[random.randint(41,54)]
                            self.tiers_final_level = random.choice(self.tiers_final)
                            self.colortext = random.choice(self.colour_list)
                            
                            self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                            self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                            
                            self.rarity_chance = random.randint(1300,1700)
                            if self.rarity_chance < 1600 and self.rarity_chance >= 1300:
                                            
                                            
                                self.status = 'tier5'
                                self.variants2_level = self.variants2[random.randint(55,68)]
                                self.tiers_final_level2 = random.choice(self.tiers_final2)
                                self.variants_level = self.variants[random.randint(55,68)]
                                self.tiers_final_level = random.choice(self.tiers_final)
                                self.colortext = random.choice(self.colour_list)
                                
                                self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                                self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                                
                                self.rarity_chance = random.randint(1600,2000)
                                if self.rarity_chance  < 1900 and self.rarity_chance >= 1600:
                                    self.status = 'tier6'
                                    

                                    self.variants2_level = self.variants2[random.randint(69,82)]
                                    self.tiers_final_level2 = random.choice(self.tiers_final2)
                                    self.variants_level = self.variants[random.randint(69,82)]
                                    self.tiers_final_level = random.choice(self.tiers_final)
                                    self.colortext = random.choice(self.colour_list)
                                    
                                    self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                                    self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                                
                                    self.rarity_chance = random.randint(1900,2300)
                                    if self.rarity_chance < 2200 and self.rarity_chance >= 1900:
                                        
                                        self.status = 'tier7'
                                        self.variants2_level = self.variants2[random.randint(83,96)]
                                        self.tiers_final_level2 = random.choice(self.tiers_final2)
                                        self.variants_level = self.variants[random.randint(83,96)]
                                        self.tiers_final_level = random.choice(self.tiers_final)
                                        self.colortext = random.choice(self.colour_list)
                                        
                                        self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                                        self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                                        
                                        self.rarity_chance = random.randint(2200,2600)
                                        if self.rarity_chance < 2500 and self.rarity_chance >= 2200:
                                            
                                            
                                            self.status = 'tier8'
                                            self.variants2_level = self.variants2[random.randint(97,110)]
                                            self.tiers_final_level2 = random.choice(self.tiers_final2)
                                            self.variants_level = self.variants[random.randint(97,110)]
                                            self.tiers_final_level = random.choice(self.tiers_final)
                                            self.colortext = random.choice(self.colour_list)
                                            
                                            self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                                            self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                                            
                                            self.rarity_chance = random.randint(2500,2900)
                                            if self.rarity_chance < 2800 and self.rarity_chance >= 2500:
                                                
                                                
                                                self.status = 'tier9'
                                                self.variants2_level = self.variants2[random.randint(111,124)]
                                                self.tiers_final_level2 = random.choice(self.tiers_final2)
                                                self.variants_level = self.variants[random.randint(111,124)]
                                                self.tiers_final_level = random.choice(self.tiers_final)
                                                self.colortext = random.choice(self.colour_list)
                                                
                                                self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                                                self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                                                
                                                self.rarity_chance = random.randint(2800,3200)
                                                if self.rarity_chance < 3100 and self.rarity_chance >= 2800:
                                                    
                                                    
                                                    self.status = 'tier10'
                                                    self.variants2_level = self.variants2[random.randint(125,136)]
                                                    self.tiers_final_level2 = random.choice(self.tiers_final2)
                                                    self.variants_level = self.variants[random.randint(125,136)]
                                                    self.tiers_final_level = random.choice(self.tiers_final)
                                                    self.colortext = random.choice(self.colour_list)
                                                    
                                                    self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                                                    self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
        else:
            self.rarity = None

                
                
                
                
                #
        
        
        path = random.choice(self.egg_paths)
        for file in os.listdir(path):
            if file.lower().endswith('.png'):
                egg_path_full = os.path.join(path,file)
                  
                image = pygame.transform.scale(pygame.image.load(egg_path_full).convert_alpha(),(self.egg_size,self.egg_size))
                self.egg_image_list.append(image
                    )
   
                    
        self.state = 1
        self.activate = True
        self.state_change_time = 0
        self.healer = False
        
        
        
        self.speed = random.uniform(3.0,7.0)
        if self.state == 1:
            self.image =random.choice(self.egg_image_list)
            if self.image in os.listdir(self.egg_paths[1]):
                self.healer = True
            
      
       
        if self.brightness == 1:
            self.image = lighten_image(self.image,random.uniform(0.00000,0.90000))
        if self.brightness == 0:
            self.image = darken_image(self.image,random.uniform(0.00000,0.900000))
            
        self.image = tint_image(self.image,random.randint(0,360))
    
        self.rect = self.image.get_rect(center = (x,y))
        self.track_pos_x = 0
        self.track_pos_y = 0 
        
       
                
        
            
        if self.star_mutation_chance == 1:
            self.star_mutation = True
            self.mutated = True
            self.star_text = ''.join(self.stars_types[random.randint(0,len(self.stars_types)-1)] for i in range(random.randint(1,7)) )
            self.star_colortext = random.choice(self.colour_list)
            
            for s in star_text:
               
                self.star_strength += int(self.stars_types.index(s))
                
        self.font = pygame.font.SysFont('Arial Narrow', 7)
        
        if self.rare == True and self.rarity != None :
            self.font = pygame.font.SysFont('Segoe UI Symbol', 7)
            self.colortext = random.choice(self.colour_list)
            if self.colortext in colordict.THECOLORS.keys():
                self.rarity_text = self.font.render(str(self.rare_level) ,True,pygame.Color(self.colortext))
            elif self.colortext in mcolors.XKCD_COLORS.keys():
                self.rarity_text = self.font.render(str(self.rare_level) ,True,pygame.Color(mcolors.XKCD_COLORS[self.colortext]))
            elif self.colortext in mcolors.CSS4_COLORS.keys():
                self.rarity_text = self.font.render(str(self.rare_level) ,True,pygame.Color(mcolors.CSS4_COLORS[self.colortext]))
            elif self.colortext in colornames._colors.keys():
                self.rarity_text = self.font.render(str(self.rare_level) ,True,pygame.Color(colornames._colors[self.colortext]))
            
                
            
            x2 = 0
            
            y2 = self.image.get_height() - self.rarity_text.get_height() +2
            self.image.blit(self.rarity_text,(x2,y2))
        else:
            pass
        
        if self.mineral_mutation == True :
            self.font = pygame.font.SysFont('Arial Narrow', 7)
        
            
            if self.colortext2 in colordict.THECOLORS.keys():
                self.mineralmutationtext = self.font.render(str(self.mineral_name) ,True,pygame.Color(self.colortext2)
                                                            )
      
                
            elif self.colortext2 in mcolors.XKCD_COLORS.keys():
                self.mineralmutationtext = self.font.render(str(self.mineral_name) ,True,pygame.Color(mcolors.XKCD_COLORS[self.colortext2]))
         
            elif self.colortext2 in mcolors.CSS4_COLORS.keys():
                self.mineralmutationtext = self.font.render(str(self.mineral_name) ,True,pygame.Color(mcolors.CSS4_COLORS[self.colortext2]))
          
            elif self.colortext2 in colornames._colors.keys():
                self.mineralmutationtext = self.font.render(str(self.mineral_name) ,True,pygame.Color(colornames._colors[self.colortext2]))
             
                
                
            
            x2 = 0
            
            y2 = -0.5
            self.image.blit(self.mineralmutationtext,(x2,y2))
            self.image = lighten_image(self.image,0.3)
            
            
        else:
            pass
        
        
        if self.star_mutation == True:
            self.font = pygame.font.SysFont('Segoe UI Symbol', 7)
            if self.star_colortext in colordict.THECOLORS.keys():
                self.star_colortext = pygame.Color(self.star_colortext)
                                                            
      
                
            elif self.star_colortext in mcolors.XKCD_COLORS.keys():
                self.star_colortext = pygame.Color(mcolors.XKCD_COLORS[self.star_colortext])
         
            elif self.star_colortext in mcolors.CSS4_COLORS.keys():
                self.star_colortext = pygame.Color(mcolors.CSS4_COLORS[self.star_colortext])
          
            elif self.star_colortext in colornames._colors.keys():
                self.star_colortext = pygame.Color(colornames._colors[self.star_colortext])
            self.starmutationtext = self.font.render(f'{self.star_text}',True,self.star_colortext)
            x2 = 0
            y2 = 0.5
            self.image.blit(self.starmutationtext,(x2,y2))
        else:
            pass
        self.score_add = 0.1
        if self.rare == True:
            self.score_add += float(f'0.{self.rarity}')
        if self.mineral_mutation == True:
            self.score_add += 0.3
        if self.star_mutation == True:
            self.score_add = float(f'0.{self.star_strength}')

        
    def update(self):
        
        if self.activate == True:
           
            self.track_pos_x = player.rect.x + random.randint(-30,30)
            self.track_pos_y = player.rect.y + random.randint(-30,30)
            
                       
        
            
        
           
                    
  
                    
        # Movement logic (use vector math from earlier)
        if self.track_pos_x != 0 and self.track_pos_y != 0:
            
            dx = self.track_pos_x - self.rect.x
            dy = self.track_pos_y - self.rect.y
            distance = max(1, (dx**2 + dy**2)**0.5)
            self.rect.x += (dx / distance) * self.speed
            self.rect.y += (dy / distance) * self.speed
                
        
    
        
        
                    
                
                
        
        
        

        
class Pet(pygame.sprite.Sprite):
    def __init__(self,x,y):
        super().__init__()
        self.egg_size = random.randint(20,50)
        self.egg_paths = ['pet_images/eggs/v1','pet_images/eggs/v2','pet_images/eggs/v3','pet_images/eggs/v4','pet_images/eggs/v5']
        self.egg_image_list = [
            
                
        ]
        
        self.brightness = random.randint(0,1)
        
        self.stars_types = stars_types
        self.star_mutation = False
        self.mutations = []
        self.mineral_mutation = False
        self.mineral_mutation_type = 0
        self.mineral_name = 0
       
        
        self.mineral_mutation_chance = random.randint(1,2)
        self.star_mutation_chance = random.randint(1,3)
        #self.minerals_list:7982
        #self.minerals_names_list:7958
        #self.colour_list:3328
        #self.minerals_colors_list:3216  
        self.colour_list = colors_list
        self.small_mutations = alchemical_symbols
        self.small_mutations_chance = random.randint(1,5)
        #self.small_mutations_chance = 1
        self.small_mutations_text = f''
        self.small_mutated = False
        self.small_colortext = f'None'
        self.small_health = 0
        
        
        self.colortext = f'None'
        self.colortext2 = f'None'
        self.colorname = 0
        self.mineral_name_true = 0
        self.minerals_list = minerals_mutations_list
        self.minerals_names_list = short_mineral_names
        self.minerals_colors_list = short_color_names
        self.star_text = 0
        self.star_colortext = 0
        self.star_strength = 0
        self.minerals_locations_mutation_chance = 0
        self.mineral_location = 0
        self.mineral_long_location = 0
        self.timer = 0
        
      
        self.mineral_time_periods_mutation_true = 0
        self.mineral_time_periods_mutation = 0
        self.mineral_time_period =  0
        self.long_mineral_time_period = 0
        self.speed_mutation = 0
        self.speed_mutation_chance = random.randint(1,5)
        self.speed_mutated = False
      
        
        self.mineral_locations = list(locations_list)
        self.short_mineral_locations = list(short_locations_list)
        self.mineral_time_periods = list(short_time_periods)
        self.long_mineral_time_periods = list(time_periods)
        


        
        
        if self.mineral_mutation_chance == 1:
            self.mutated = True
            self.mineral_mutation = True
           
            self.mineral_mutation_type = random.choice(self.minerals_list)
            
            
            self.mineral_name = self.minerals_names_list[self.minerals_list.index(self.mineral_mutation_type)-1]
            self.random_color = random.choice(self.minerals_colors_list)
            self.colortext2 = self.colour_list[self.minerals_colors_list.index(self.random_color)]
             
            self.colorname = self.minerals_colors_list[self.minerals_colors_list.index(self.random_color)-1]
            self.mineral_full_name = self.minerals_list[self.minerals_names_list.index(self.mineral_name)-1                            ]
            self.mineral_name_true = self.minerals_list[self.minerals_names_list.index(self.mineral_name)-1                            ]
            self.full_color_name = self.colour_list[self.minerals_colors_list.index(self.colorname)]
            self.mineral_name = f'{self.colorname}-{self.mineral_name}'
            self.mineral_full_name = f'{self.full_color_name}-{self.mineral_full_name}'
            self.mineral_time_periods_mutation_true = random.randint(1,5)
            self.minerals_locations_mutation_chance = random.randint(1,3)
            if self.mineral_time_periods_mutation_true == 5 :
                self.mineral_name = self.minerals_names_list[self.minerals_list.index(self.mineral_mutation_type)-1]
                self.random_color = random.choice(self.minerals_colors_list)
                self.colortext2 = self.colour_list[self.minerals_colors_list.index(self.random_color)]
                
                self.colorname = self.minerals_colors_list[self.minerals_colors_list.index(self.random_color)-1]
                self.mineral_full_name = self.minerals_list[self.minerals_names_list.index(self.mineral_name)-1]
                self.mineral_name_true = self.minerals_list[self.minerals_names_list.index(self.mineral_name)-1                            ]
                self.full_color_name = self.colour_list[self.minerals_colors_list.index(self.colorname)]
                self.mineral_time_periods_mutation = True
                self.mineral_time_period = random.choice(self.mineral_time_periods)
                self.long_mineral_time_period = self.long_mineral_time_periods[self.mineral_time_periods.index(self.mineral_time_period)]
                self.mineral_name = f'{self.mineral_time_period}-{self.colorname}-{self.mineral_name}'
                
                
            if self.minerals_locations_mutation_chance == 1:
                self.mineral_name = self.minerals_names_list[self.minerals_list.index(self.mineral_mutation_type)-1]
                self.random_color = random.choice(self.minerals_colors_list)
                self.colortext2 = self.colour_list[self.minerals_colors_list.index(self.random_color)]
                self.mineral_location = random.choice(self.short_mineral_locations)
                self.mineral_long_location = self.mineral_locations[self.short_mineral_locations.index(self.mineral_location)]
                self.mineral_name = f'{self.mineral_location}-{self.colorname}-{self.mineral_name}'
                
   
            
        self.status = None
            

            
        self.rarity_chance =0
        self.rarity = None
        self.variants = variants
        self.variants2 = variants2
        self.tiers_final = tiers_final
        self.tiers_final2 = tiers_final
            
            
            

        
        
            
            
            
        self.mutated = None
        self.mutation_type = 0
            
        self.mutations = []
        self.rare = 0
        self.rare_level = None
        self.variants2_level = None
        self.variants_level = None
        self.tiers_final_level = None
        self.tiers_final_level2 = None
        self.rare_status = random.randint(1,2)
        if self.rare_status == 1:
            self.rare = True
        else:
            self.rare = False
            
        if self.rare == True:
        
      
            self.rarity_chance = random.randint(1,500)
            
            if self.rarity_chance < 400:
                
                self.status = 'tier1'
                self.variants2_level = self.variants2[random.randint(0,12)]
                self.tiers_final_level2 = random.choice(self.tiers_final2)
                self.variants_level = self.variants[random.randint(0,12)]
                self.tiers_final_level = random.choice(self.tiers_final)
                self.colortext = random.choice(self.colour_list)
            
                self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                
                self.rarity_chance = random.randint(400,800)
                if self.rarity_chance < 700 and self.rarity_chance >= 400:
                    
                    self.status = 'tier2'
                    
                    self.variants2_level = self.variants2[random.randint(13,26)]
                    self.tiers_final_level2 = random.choice(self.tiers_final2)
                    self.variants_level = self.variants[random.randint(13,26)]
                    self.tiers_final_level = random.choice(self.tiers_final)
                    self.colortext = random.choice(self.colour_list)
                
                    self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                    self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                    
                    self.rarity_chance = random.randint(800,1100)
                    if self.rarity_chance < 1000 and self.rarity_chance >= 700:
                        
                        self.status = 'tier3'
                        self.variants2_level = self.variants2[random.randint(27,40)]
                        self.tiers_final_level2 = random.choice(self.tiers_final2)
                        self.variants_level = self.variants[random.randint(27,40)]
                        self.tiers_final_level = random.choice(self.tiers_final)
                        self.colortext = random.choice(self.colour_list)
                    
                        self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                        self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                    
                        self.rarity_chance = random.randint(1000,1400)
                        if self.rarity_chance <1300 and self.rarity_chance >= 1000:
                        
                            
                            self.status = 'tier4'
                            self.variants2_level = self.variants2[random.randint(41,54)]
                            self.tiers_final_level2 = random.choice(self.tiers_final2)
                            self.variants_level = self.variants[random.randint(41,54)]
                            self.tiers_final_level = random.choice(self.tiers_final)
                            self.colortext = random.choice(self.colour_list)
                            
                            self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                            self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                            
                            self.rarity_chance = random.randint(1300,1700)
                            if self.rarity_chance < 1600 and self.rarity_chance >= 1300:
                                            
                                            
                                self.status = 'tier5'
                                self.variants2_level = self.variants2[random.randint(55,68)]
                                self.tiers_final_level2 = random.choice(self.tiers_final2)
                                self.variants_level = self.variants[random.randint(55,68)]
                                self.tiers_final_level = random.choice(self.tiers_final)
                                self.colortext = random.choice(self.colour_list)
                                
                                self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                                self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                                
                                self.rarity_chance = random.randint(1600,2000)
                                if self.rarity_chance  < 1900 and self.rarity_chance >= 1600:
                                    self.status = 'tier6'
                                    

                                    self.variants2_level = self.variants2[random.randint(69,82)]
                                    self.tiers_final_level2 = random.choice(self.tiers_final2)
                                    self.variants_level = self.variants[random.randint(69,82)]
                                    self.tiers_final_level = random.choice(self.tiers_final)
                                    self.colortext = random.choice(self.colour_list)
                                    
                                    self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                                    self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                                
                                    self.rarity_chance = random.randint(1900,2300)
                                    if self.rarity_chance < 2200 and self.rarity_chance >= 1900:
                                        
                                        self.status = 'tier7'
                                        self.variants2_level = self.variants2[random.randint(83,96)]
                                        self.tiers_final_level2 = random.choice(self.tiers_final2)
                                        self.variants_level = self.variants[random.randint(83,96)]
                                        self.tiers_final_level = random.choice(self.tiers_final)
                                        self.colortext = random.choice(self.colour_list)
                                        
                                        self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                                        self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                                        
                                        self.rarity_chance = random.randint(2200,2600)
                                        if self.rarity_chance < 2500 and self.rarity_chance >= 2200:
                                            
                                            
                                            self.status = 'tier8'
                                            self.variants2_level = self.variants2[random.randint(97,110)]
                                            self.tiers_final_level2 = random.choice(self.tiers_final2)
                                            self.variants_level = self.variants[random.randint(97,110)]
                                            self.tiers_final_level = random.choice(self.tiers_final)
                                            self.colortext = random.choice(self.colour_list)
                                            
                                            self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                                            self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                                            
                                            self.rarity_chance = random.randint(2500,2900)
                                            if self.rarity_chance < 2800 and self.rarity_chance >= 2500:
                                                
                                                
                                                self.status = 'tier9'
                                                self.variants2_level = self.variants2[random.randint(111,124)]
                                                self.tiers_final_level2 = random.choice(self.tiers_final2)
                                                self.variants_level = self.variants[random.randint(111,124)]
                                                self.tiers_final_level = random.choice(self.tiers_final)
                                                self.colortext = random.choice(self.colour_list)
                                                
                                                self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                                                self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
                                                
                                                self.rarity_chance = random.randint(2800,3200)
                                                if self.rarity_chance < 3100 and self.rarity_chance >= 2800:
                                                    
                                                    
                                                    self.status = 'tier10'
                                                    self.variants2_level = self.variants2[random.randint(125,136)]
                                                    self.tiers_final_level2 = random.choice(self.tiers_final2)
                                                    self.variants_level = self.variants[random.randint(125,136)]
                                                    self.tiers_final_level = random.choice(self.tiers_final)
                                                    self.colortext = random.choice(self.colour_list)
                                                    
                                                    self.rare_level = f'{self.variants2_level}{self.tiers_final_level2}-{self.variants_level}{self.tiers_final_level}'
                                                    self.rarity = self.variants2.index(self.variants2_level)*self.tiers_final2.index(self.tiers_final_level2)*self.variants.index(self.variants_level)*self.tiers_final.index(self.tiers_final_level)*self.colour_list.index(self.colortext)
        else:
            self.rarity = None

                
                
                
                
                #
        
        
        for path in self.egg_paths:
            for file in os.listdir(path):
                if file.lower().endswith('.png'):
                    egg_path_full = os.path.join(path,file)
                  
                    image = pygame.transform.scale(pygame.image.load(egg_path_full).convert_alpha(),(self.egg_size,self.egg_size))
                    self.egg_image_list.append(image
                        )
   
                    
        self.state = 1
        self.activate = False
        self.state_change_time = 0
        
        
        
        self.speed = random.uniform(2.0,4.0)
        if self.state == 1:
            self.image =random.choice(self.egg_image_list)
      
       
        if self.brightness == 1:
            self.image = lighten_image(self.image,random.uniform(0.00000,0.90000))
        if self.brightness == 0:
            self.image = darken_image(self.image,random.uniform(0.00000,0.900000))
            
        self.image = tint_image(self.image,random.randint(0,360))
    
        self.rect = self.image.get_rect(center = (x,y))
        self.track_pos_x = 0
        self.track_pos_y = 0 
        
       
                
        
            
        if self.star_mutation_chance == 1:
            self.star_mutation = True
            self.mutated = True
            self.star_text = ''.join(self.stars_types[random.randint(0,len(self.stars_types)-1)] for i in range(random.randint(1,7)) )
            self.star_colortext = random.choice(self.colour_list)
            
            for s in star_text:
               
                self.star_strength += int(self.stars_types.index(s))
                
        self.font = pygame.font.SysFont('Arial Narrow', 7)
        
        if self.rare == True and self.rarity != None :
            self.font = pygame.font.SysFont('Segoe UI Symbol', 7)
            self.colortext = random.choice(self.colour_list)
            if self.colortext in colordict.THECOLORS.keys():
                self.rarity_text = self.font.render(str(self.rare_level) ,True,pygame.Color(self.colortext))
            elif self.colortext in mcolors.XKCD_COLORS.keys():
                self.rarity_text = self.font.render(str(self.rare_level) ,True,pygame.Color(mcolors.XKCD_COLORS[self.colortext]))
            elif self.colortext in mcolors.CSS4_COLORS.keys():
                self.rarity_text = self.font.render(str(self.rare_level) ,True,pygame.Color(mcolors.CSS4_COLORS[self.colortext]))
            elif self.colortext in colornames._colors.keys():
                self.rarity_text = self.font.render(str(self.rare_level) ,True,pygame.Color(colornames._colors[self.colortext]))
            
                
            
            x2 = 0
            
            y2 = self.image.get_height() - self.rarity_text.get_height() +2
            self.image.blit(self.rarity_text,(x2,y2))
        else:
            pass
        
        if self.mineral_mutation == True :
            self.font = pygame.font.SysFont('Arial Narrow', 7)
        
            
            if self.colortext2 in colordict.THECOLORS.keys():
                self.mineralmutationtext = self.font.render(str(self.mineral_name) ,True,pygame.Color(self.colortext2)
                                                            )
      
                
            elif self.colortext2 in mcolors.XKCD_COLORS.keys():
                self.mineralmutationtext = self.font.render(str(self.mineral_name) ,True,pygame.Color(mcolors.XKCD_COLORS[self.colortext2]))
         
            elif self.colortext2 in mcolors.CSS4_COLORS.keys():
                self.mineralmutationtext = self.font.render(str(self.mineral_name) ,True,pygame.Color(mcolors.CSS4_COLORS[self.colortext2]))
          
            elif self.colortext2 in colornames._colors.keys():
                self.mineralmutationtext = self.font.render(str(self.mineral_name) ,True,pygame.Color(colornames._colors[self.colortext2]))
             
                
                
            
            x2 = 0
            
            y2 = -0.5
            self.image.blit(self.mineralmutationtext,(x2,y2))
            self.image = lighten_image(self.image,0.3)
            
            
        else:
            pass
        
        
        if self.star_mutation == True:
            self.font = pygame.font.SysFont('Segoe UI Symbol', 7)
            if self.star_colortext in colordict.THECOLORS.keys():
                self.star_colortext = pygame.Color(self.star_colortext)
                                                            
      
                
            elif self.star_colortext in mcolors.XKCD_COLORS.keys():
                self.star_colortext = pygame.Color(mcolors.XKCD_COLORS[self.star_colortext])
         
            elif self.star_colortext in mcolors.CSS4_COLORS.keys():
                self.star_colortext = pygame.Color(mcolors.CSS4_COLORS[self.star_colortext])
          
            elif self.star_colortext in colornames._colors.keys():
                self.star_colortext = pygame.Color(colornames._colors[self.star_colortext])
            self.starmutationtext = self.font.render(f'{self.star_text}',True,self.star_colortext)
            x2 = 0
            y2 = 0.5
            self.image.blit(self.starmutationtext,(x2,y2))
        else:
            pass
        self.wait_time = random.randint(1000,3000)

            
    def update(self):
        
        if self.activate == True:
           
            self.track_pos_x = player.rect.x + random.randint(-30,30)
            self.track_pos_y = player.rect.y + random.randint(-30,30)
            self.timer += 1
            
            
            if self.timer > self.wait_time:
                pet_hatched = Pet_Hatched(self.rect.centerx,self.rect.centery)
                pets_hatched.add(pet_hatched)
                self.kill()
                
                
            
        
            
        
           
                    
  
                    
        # Movement logic (use vector math from earlier)
        if self.track_pos_x != 0 and self.track_pos_y != 0:
            
            dx = self.track_pos_x - self.rect.x
            dy = self.track_pos_y - self.rect.y
            distance = max(1, (dx**2 + dy**2)**0.5)
            self.rect.x += (dx / distance) * self.speed
            self.rect.y += (dy / distance) * self.speed
                
        
    
        
        
                    
                
                
        
        
        


class Boss(pygame.sprite.Sprite):
    def __init__(self,x,y):
        super().__init__()
        self.image_list = [
            pygame.transform.scale(
                pygame.image.load(f'enemy images/enemy{i}.WebP').convert_alpha(),(150,150)
            ) for i in range(0,16)
        ]
        self.image_list.extend(
            pygame.transform.scale(
                pygame.image.load(f'enemy images/player_images/skin{i}.png').convert_alpha(),(150,150)
            ) for i in range(1,266)
        )
        self.type = random.choice(self.image_list)
        self.image = self.type
        self.health = (self.image_list.index(self.type)+100)*stage*5
        self.cooldown = 10
        self.rect = self.image.get_rect(center=(x,y))
        self.index = self.image_list.index(self.type)
    def draw(self,surface):
        surface.blit(self.image,self.rect)
    def attack(self):
        
        self.attack_type = random.randint(1,10)
        
        if self.attack_type == 5:
            
            for i in range(random.randint(1,10)):
                
                enemy = Enemy(self.rect.centerx,self.rect.centery,False,None,None,random.uniform(1,100))
                
                enemies.add(enemy)
        elif self.attack_type > 9 and self.attack_type != 5 :
            
            for i in range(1,random.randint(1,30)):
                projectile = Boss_projectile(boss.rect.centerx+ random.randint(-70,70),boss.rect.centery+ random.randint(-70,70),self.index if self.index < 255 else self.index-255)
                
                projectiles.add(projectile)
        
                
        elif self.attack_type < 8 and self.attack_type != 5 :
            projectile = Boss_projectile(boss.rect.centerx,boss.rect.centery+ random.randint(-70,70),self.index if self.index < 255 else self.index-255)
        
            projectiles.add(projectile)
            
    
        
        
                
        
        
    def update(self):
        global boss_here
        self.cooldown -= 1
        if self.cooldown < 0:
            self.attack_type = random.randint(1,5)
            self.attack()
            self.cooldown = 10
        self.speed = random.randint(1,5)
        if self.rect.x > player.rect.x:
            self.rect.x -= self.speed
        elif self.rect.x < player.rect.x:
            self.rect.x += self.speed
        if self.rect.y > player.rect.y:
            self.rect.y -= self.speed
        if self.rect.y < player.rect.y:
            self.rect.y += self.speed
        #bullet dodging system
        for bullet in bullets:
           
            if self.rect.colliderect(bullet.rect.inflate(20, 20)):
                self.choice = random.randint(0, 1)
                if self.choice == 0:
                    self.rect.y += random.randint(30,50)
                else:
                    self.rect.y -= random.randint(30,50)

            
            
                
              
                      
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
        elif self.rect.left < 0:
            self.rect.left = 0

        if self.rect.top < 0:
            self.rect.top = 0
        elif self.rect.bottom > SCREEN_HEIGHT:
            self.rect.bottom = SCREEN_HEIGHT

        
        if self.health < 0:
            self.kill()
            boss_here = False
        
        
        
           
class Food(pygame.sprite.Sprite):
    def __init__ (self,x,y):
        super().__init__()
        
        
        self.image_list = [pygame.transform.scale(pygame.image.load(f'item_images/consumeables/item{i}.WebP'),(30,30))for i in range(1,47)]
        self.type = random.choice(self.image_list)
        self.image = self.type
        self.index = self.image_list.index(self.type)
        
        self.rect = self.image.get_rect(center = (x,y))
        
    def draw(self,surface):
        surface.blit(self.image,self.rect)
        
        

    def update(self):
        self.rect.x -= 3
        if self.rect.x < -30:
            self.kill()
            
    def heal(self):
        global player_health
        player_health += self.index*6
        self.kill()
        
material_images_list_t1 = []
material_path = 'item_images/materials/tier 1'
for filename in os.listdir(material_path):
    if filename.lower().endswith('.png') or filename.lower().endswith('webp'):
        filename = os.path.join(material_path,filename)
        material_images_list_t1.append(
            pygame.transform.scale(
                pygame.image.load(filename).convert_alpha(),(25,25)
            )
        )
        
        
material_images_list_t2 = []
material_path = 'item_images/materials/tier 2'
for filename in os.listdir(material_path):
    if filename.lower().endswith('.png') or filename.lower().endswith('webp'):
        filename = os.path.join(material_path,filename)
        material_images_list_t2.append(
            pygame.transform.scale(
                pygame.image.load(filename).convert_alpha(),(25,25)
            )
        )
        
        
material_images_list_t3 = []
material_path = 'item_images/materials/tier 3'
for filename in os.listdir(material_path):
    if filename.lower().endswith('.png') or filename.lower().endswith('webp'):
        filename = os.path.join(material_path,filename)
        material_images_list_t3.append(
            pygame.transform.scale(
                pygame.image.load(filename).convert_alpha(),(25,25)
            )
        )
        
        
        
class Material(pygame.sprite.Sprite):
    def __init__ (self,x,y):
        super().__init__()
        
        self.tier = random.choice([1,2,3])
        
        self.image_list = []
        if self.tier == 2:
            
        
        
            self.image_list = material_images_list_t2
        elif self.tier == 1:
            self.image_list = material_images_list_t1
            
        elif self.tier == 3:
            self.image_list = material_images_list_t3
        self.minerals_list = minerals_mutations_list
        
       
            
        self.locations_list = locations_list
        self.mineral_quality_mutations_long = ['shiny','dull','clear','unclear','pure','impure','intact','cracked','smooth','rough',
                                          'tumbled','crystal','geode','molten','ionized','oxidised','ore','reflective','refractive',
                                          'translucent','crude','refined','glowing','sharp','interstellar','hollow']
        
        self.color_list = colors_list
        self.time_periods = time_periods
        self.mineral = random.choice(self.minerals_list)
        self.location= random.choice(self.locations_list)
        self.quality = random.choice(self.mineral_quality_mutations_long)
        self.color = random.choice(self.color_list)
        self.time_period = random.choice(self.time_periods)
        
        
        if self.tier == 1:
            
            self.name = f'{self.quality} {self.time_period} {self.location} {self.color} {self.mineral}'
        elif self.tier == 2:
            self.name = f'{self.quality} {self.time_period} {self.location} {self.color} {self.mineral} ore'
        elif self.tier == 3:
            self.name = f'{self.quality} {self.time_period} {self.location} {self.color} {self.mineral} dust'
            
        
        
        
        
        
        
        
        
        
        self.type = adjust_brightness(tint_image(random.choice(self.image_list),(random.randint(0,360))),random.uniform(-0.999,0.999))
        
        
        self.image = self.type
        
        
        self.rect = self.image.get_rect(center = (x,y))
        
    def draw(self,surface):
        surface.blit(self.image,self.rect)
        
        

    def update(self):
        self.rect.x -= 3
        if self.rect.x < -30:
            self.kill()
            
    def obtain(self):
        player.materials_list.append(self.name)
        player.materials_images_list.append(self.image)
        
        self.kill()
    


# Bullet class
slash_images = []
slash_images_path = 'knife_slash'
for filename in os.listdir(slash_images_path):
    if filename.lower().endswith('.png'):
        filename_full = os.path.join(slash_images_path,filename)
        slash_images.append(pygame.transform.scale(pygame.image.load(filename_full).convert_alpha(),(50,50)))
        
slashpack1 = []
for slash in slash_images:
    slashpack1.append(tint_image(slash,20))
    
slashpack2 = []
for slash in slash_images:
    slashpack2.append(tint_image(slash,40))
    
slashpack3 = []
for slash in slash_images:
    slashpack3.append(tint_image(slash,60))
slashpack4 = []
for slash in slash_images:
    slashpack4.append(tint_image(slash,80))
slashpack5 = []
for slash in slash_images:
    slashpack5.append(tint_image(slash,100))
slashpack6 = []
for slash in slash_images:
    slashpack6.append(tint_image(slash,120))
slashpack7 = []
for slash in slash_images:
    slashpack7.append(tint_image(slash,140))
slashpack8 = []
for slash in slash_images:
    slashpack8.append(tint_image(slash,160))
slashpack9 = []
for slash in slash_images:
    slashpack9.append(tint_image(slash,180))


    
class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, selected_gun):
        
        super().__init__()   
        global bullets
        self.movement = None
        self.health = 100
        if player.flipped == True:
            self.direction = 1
        if player.flipped == False:
            self.direction = 0
            
      
        if player.selected_attack == player.attack_list[0]:
            self.movement = 1
        if len(player.attack_list) > 1:
                
            if player.selected_attack == player.attack_list[1]:
                self.movement = 2
        if len(player.attack_list) >2:
            if player.selected_attack == player.attack_list[2]:
                self.movement = 3
      
            
        
        
            
            
        
            
        image = bullet_images[bullet_type % len(bullet_images)]
        self.image = pygame.transform.flip(image,False,False)
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 40
        if self.direction == 1:
            self.image = pygame.transform.flip(image,True,False)
            self.rect = self.image.get_rect(center=(x, y))
            self.speed = -40
        self.health = 500
        
            
            
            
  

    def update(self):
        if self.movement == 1:
            
            self.rect.x += self.speed
            if self.rect.left > SCREEN_WIDTH:
                self.kill()
        if len(player.attack_list) > 1:
            
            
            if self.movement == 2:
                self.speed = self.speed/3
        if len(player.attack_list)>2:
            if self.movement == 3:
                self.rect.x += self.speed
                if self.rect.x > SCREEN_WIDTH or self.rect.x < 0 :
                    
                    self.speed = -self.speed
                    self.rect.y += self.speed*random.randint(-1,1)
                    
 
class Slash(pygame.sprite.Sprite):
    def __init__(self, x, y, selected_knife,size,speed):
        
        super().__init__()   
        global slashes
        self.movement = None
        self.health = 100
        if player.flipped == True:
            self.direction = 1
        if player.flipped == False:
            self.direction = 0
        
            
      
        
        
        
            
            
        
            
        image = slash_images[slash_type % len(bullet_images)]
        image = pygame.transform.scale(image,(size,size))
        self.image = pygame.transform.flip(image,False,False)
        self.rect = self.image.get_rect(center=(x, y))
        
        if self.direction == 1:
            
            self.rect = self.image.get_rect(center=(x, y))
            self.speed = -speed
        if self.direction == 0:
            self.image = pygame.transform.flip(image,True,False)
            self.speed = speed
        self.health = 500
        
            
            
            
  

    def update(self):
        self.rect.x += self.speed

        
        if self.health < 0:
            self.kill()
        


                    



  
                    
            
            
                
        


#try:
 #   except error

# Create sprite groups
player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
enemies = pygame.sprite.Group()
bullets = pygame.sprite.Group()
foods = pygame.sprite.Group()
bosses = pygame.sprite.Group()
projectiles = pygame.sprite.Group()
pets = pygame.sprite.Group()
pets_hatched = pygame.sprite.Group()
slashes = pygame.sprite.Group()
materials = pygame.sprite.Group()
bullet_type = 0
slash_type = 0
slash_choose_cooldown = 0
slash_choose_cooldown_limit = 10
final_boss_killed = False

bullet_cooldown = 0
slash_speed = 3
slash_size = 50
bullet_cooldown_limit = 10
first_limit = 1000
limit = first_limit


# Main game loop
running = True
while running:
    screen.fill(WHITE)
    if player_health > 0:
        
        player.player_input() 
        player.border_check()
        player.update_cooldown()
        
   

    keys = pygame.key.get_pressed()
    
    glitch_chance = random.randint(1,5000)
  
    
    #critical_error_chance = random.randint(1,100)
    
    def change_bullet():
        global bullet_type,bullet_cooldown
        if bullet_cooldown == 0:
            bullet_type = (bullet_type + 1)% 200
            bullet_cooldown = bullet_cooldown_limit
        
        
    def change_slash():
        global slash_type,slash_choose_cooldown,slash_choose_cooldown_limit
        if slash_choose_cooldown == 0:
            slash_type = (slash_type + 1)% len(slash_images)
            slash_choose_cooldown = slash_choose_cooldown_limit
            
    def change_slash_speed():
        global slash_speed
        if slash_speed < 40:
            slash_speed += 1
        else:
            slash_speed = 3
        return slash_speed
            
    
    def change_slash_size():
        global slash_size
        slash_size += 1
        if slash_size > 200:
            slash_size = 50
        return slash_size
    
  

    
        
            
    
    def update_cooldown():
        global bullet_cooldown ,slash_choose_cooldown
        if bullet_cooldown > 0:
            bullet_cooldown -= 1
        if slash_choose_cooldown > 0:
            slash_choose_cooldown -= 1

    

    # Event handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT: 
            running = False


    
    if keys[pygame.K_SPACE]:
        if player.weapon_class == player.weapon_classes[0]:
      
                
            bullet = Bullet(player.rect.centerx, player.rect.centery, bullet_type)            
            bullets.add(bullet)
        elif player.weapon_class == player.weapon_classes[1]:
            slash = Slash(player.rect.centerx,player.rect.centery,slash_type,slash_size,slash_speed)
            slashes.add(slash)
        
    if player.selected_attack == 2:
        for bullet in bullets:
            bullet.health -= 0.5
            if bullet.health <= 0:
                bullet.kill()
 
      
     
            
    if keys[pygame.K_2]:
        change_bullet()
        update_cooldown()
    if keys[pygame.K_BACKSPACE]:
        change_slash()
        update_cooldown()
        
    if keys[pygame.K_TAB]:
        change_slash_size()
    if keys[pygame.K_q]:
        change_slash_speed()
        
        

   
    
     
    

    if spawn_timer > random.randint(1000, 7000) and boss_here == False:
        
        
        
                
      
        for i in range(random.randint(2,7)):
            enemy = Enemy(random.randint(0,SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT),False,None,None,random.uniform(1,100))
            enemies.add(enemy)
            print(f'{enemy.type},{enemy.variant}{enemy.hue},{enemy.saturation},{enemy.rare_level},{enemy.colortext},{enemy.status},{enemy.rarity},{enemy.health_mutated},{enemy.deathsplit_mutated},{enemy.mineral_name}y')
    
    
                
        spawn_timer = 0
        
        
    if glitch_chance == 5:
        glitch_type = random.randint(1,5)
        
        
        
        if glitch_type ==5:
            for i in range(random.randint(1,10)):
                
                enemy = Enemy(random.randint(0,SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT),False,None,None,random.uniform(1,100))
                    
                enemy.type = enemy.types[21]
                enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/glitch_images/glitch.png').convert_alpha(),(enemy.size,enemy.size))
                
                enemies.add(enemy)
                print(f'{enemy.type},{enemy.variant}{enemy.hue},{enemy.saturation},{enemy.rare_level},{enemy.colortext},{enemy.status},{enemy.rarity},{enemy.health_mutated},{enemy.deathsplit_mutated},{enemy.mineral_name}y')
        if glitch_type == 4:
            for i in range(random.randint(1,10)):
                
                enemy = Enemy(random.randint(0,SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT),False,None,None,random.uniform(1,100)) 
                enemy.type = enemy.types[20]
                enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/bug_images/bug.png').convert_alpha(),(enemy.size,enemy.size))
                
                enemies.add(enemy)
                print(f'{enemy.type},{enemy.variant}{enemy.hue},{enemy.saturation},{enemy.rare_level},{enemy.colortext},{enemy.status},{enemy.rarity},{enemy.health_mutated},{enemy.deathsplit_mutated},{enemy.mineral_name}y')
                
        if glitch_type == 3:
            for i in range(random.randint(1,10)):
                
                enemy = Enemy(random.randint(0,SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT),False,None,None,random.uniform(1,100))
                    
                enemy.type = enemy.types[22]
                enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/error_images/error.png').convert_alpha(),(enemy.size,enemy.size))
                
                enemies.add(enemy)
                print(f'{enemy.type},{enemy.variant}{enemy.hue},{enemy.saturation},{enemy.rare_level},{enemy.colortext},{enemy.status},{enemy.rarity},{enemy.health_mutated},{enemy.deathsplit_mutated},{enemy.mineral_name}y')
                
        if glitch_type == 2:
            for i in range(random.randint(1,10)):
                
                enemy = Enemy(random.randint(0,SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT),False,None,None,random.uniform(1,100))
                    
                enemy.type = enemy.types[23]
                enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/critical_error_images/critical_error.png').convert_alpha(),(enemy.size,enemy.size))
                
                enemies.add(enemy)
                print(f'{enemy.type},{enemy.variant}{enemy.hue},{enemy.saturation},{enemy.rare_level},{enemy.colortext},{enemy.status},{enemy.rarity},{enemy.health_mutated},{enemy.deathsplit_mutated},{enemy.mineral_name}y')
        if glitch_type == 1:
            for i in range(random.randint(1,10)):
                
                enemy = Enemy(random.randint(0,SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT),False,None,None,random.uniform(1,100))
                    
                enemy.type = enemy.types[24]
                enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/crash_images/crash.png').convert_alpha(),(enemy.size,enemy.size))
                
                enemies.add(enemy)
                print(f'{enemy.type},{enemy.variant}{enemy.hue},{enemy.saturation},{enemy.rare_level},{enemy.colortext},{enemy.status},{enemy.rarity},{enemy.health_mutated},{enemy.deathsplit_mutated},{enemy.mineral_name}y')
                
    if march_timer >random.randint(5000,9000):
        for i in range(random.randint(5,10)):
            enemy = Enemy(random.randint(0,SCREEN_WIDTH), SCREEN_HEIGHT//2,True,'random','random',random.uniform(1,100))
            enemies.add(enemy)
            print(f'{enemy.type},{enemy.variant}{enemy.hue},{enemy.saturation},{enemy.rare_level},{enemy.colortext},{enemy.status},{enemy.rarity},{enemy.health_mutated},{enemy.deathsplit_mutated},{enemy.mineral_name}y')
            enemy1 = Enemy(random.randint(0,SCREEN_WIDTH), SCREEN_HEIGHT//2,True,'random','random',random.uniform(1,100))
            enemies.add(enemy1)
            print(f'{enemy1.type},{enemy1.variant}{enemy1.hue},{enemy1.saturation},{enemy1.rare_level},{enemy1.colortext},{enemy1.status},{enemy1.rarity},{enemy1.health_mutated},{enemy1.deathsplit_mutated},{enemy1.mineral_name}y')
            
            print('march detected')
            
        march_timer = 0
    
    
    
                
            
                       
            
            
    
                
                
                
                

    if index == 0:
        
        spawn_timer += random.randint(5,10)
        march_timer += random.randint(5,10)
    else:
        spawn_timer += random.randint(15,30)
        march_timer += random.randint(5,10)

    # Update bullets and enemies
    bullets.update()

    enemies.update()
    foods.update()
    bosses.update()
    projectiles.update()
    pets.update()
    pets_hatched.update()
    slashes.update()
    materials.update()
    
    background_img = pygame.transform.scale(background_img_list[index].convert_alpha(),(1000,1000))
    if distance ==50000:
        boss = Boss(SCREEN_WIDTH,SCREEN_HEIGHT//2)
        bosses.add(boss)
        boss_here = True
    if distance >= 50000 and boss_here == False:
        index += 1
        distance = 0
        stage += 1
    else:
        index = index
    if index >= len(background_img_list):
        index = 0
    

    # Check collisions
    
    
                
                
         
   
    
  
    if player.selected_attack == 1 or player.selected_attack ==  3:
        
        for enemy in pygame.sprite.groupcollide(enemies, bullets, False,True): 
            
            if enemy.type != enemy.types[20] and enemy.type != enemy.types[21] and enemy.type != enemy.types[22] and enemy.type != enemy.types[23]:
                
                enemy.health -= (10 + (weapon_ID*0.01 + bullet_type*0.01)*0.005*(LVL*4))/300
                print((10 + (weapon_ID*0.01 + bullet_type*0.01)*0.005*(LVL*4))/300)
                print(enemy.health)
            else:
                #
                enemy.health -= 9999
           
                #enemy.health -= 9999999999999 
    
            bullet.kill()
            if enemy.mineral_mutation != True:
                enemy.hit()
            else:
                pass
            score += 1 + weapon_ID
            limit -= 1 + weapon_ID
            
            if enemy.health <= 0:
                
                if enemy.chance  ==1:
                    for i in range(1,10):
                        food = Food(enemy.rect.x+random.randint(-10,10),enemy.rect.y+random.randint(-10,10))
                        foods.add(food)
                if enemy.pet_drop_chance == 5:
                    for i in range(random.randint(1,5)):
                        pet = Pet(enemy.rect.x+random.randint(-10,10),enemy.rect.y+random.randint(-10,10))
                        pets.add(pet)
                        
                if enemy.material_chance == 1:
                    material = Material(enemy.rect.x,enemy.rect.y)
                    materials.add(material)
                if enemy.rare == True and enemy.rarity != None and enemy.rare_level != None:       
                              
                    score_added =enemy.rarity*10**-(len(str(enemy.rarity))-3)*5
                    limit -= enemy.rarity*10**-(len(str(enemy.rarity))-3)*5
                    
                    
                    score += score_added
                    print(f'{score_added},rarity:{enemy.rarity}')
                if enemy.mineral_mutation == True and enemy.rare != None and enemy.rare_level != None:
                    score_added =enemy.rarity*10**-(len(str(enemy.rarity))-3)*5
                    score += score_added + enemy.minerals_list.index(enemy.mineral_name_true)/10 + enemy.colour_list.index(enemy.full_color_name)/10
                    limit -= score_added + enemy.minerals_list.index(enemy.mineral_name_true)/10 + enemy.colour_list.index(enemy.full_color_name)/10
                elif enemy.mineral_mutation == True:
                    score += enemy.minerals_list.index(enemy.mineral_name_true)/10 + enemy.colour_list.index(enemy.full_color_name)/10 
                    limit -= enemy.minerals_list.index(enemy.mineral_name_true)/10 + enemy.colour_list.index(enemy.full_color_name)/10
                    if enemy.mineral_quality_mutation_chance == 8:
                        score += enemy.minerals_list.index(enemy.mineral_name_true)/10 + enemy.colour_list.index(enemy.full_color_name)/10 + enemy.mineral_quality_mutations.index(enemy.mineral_quality_mutation)
                        limit -= enemy.minerals_list.index(enemy.mineral_name_true)/10 + enemy.colour_list.index(enemy.full_color_name)/10 + enemy.mineral_quality_mutations.index(enemy.mineral_quality_mutation)
                if enemy.variant_mutated == True:
                    score_added = enemy.types.index(enemy.type) + bullet_type*weapon_ID*LVL*enemy.variant_mutation_multiplier
                    score += score_added
                    limit -= score_added
                  
                else:
                    score_added = enemy.types.index(enemy.type) + bullet_type*weapon_ID*LVL
                    score += score_added
                    limit -= score_added
                    print(f'{score_added},rarity:{enemy.rarity}')
                    
                if enemy.deathsplit_mutated == True:
                    for i in range(enemy.split_num):
                        enemy.kill()
                        enemy = Enemy(enemy.rect.centerx + random.randint(-10,10),enemy.rect.centery + random.randint(-10,10),False,None,None,random.uniform(1,100))
                        enemies.add(enemy)
                    kills += 1
                    break
                
                if enemy.type == enemy.types[21]:
                    player_health -= 20
                   
                    
                    break
               
                if enemy.type == enemy.types[23]:
                    enemy.kill()
                    for i in range(random.randint(1,3)):
                        new_enemy = Enemy(enemy.rect.centerx + random.randint(-10,10),enemy.rect.centery + random.randint(-10,10),False,None,None,random.uniform(1,100))
                        new_enemy.type = new_enemy.types[random.randint(0,24)]
                        new_enemy.image = random.choice(all_images)
                        sizes_list = [10,20,30,40,50,60,70]
                        size = random.choice(sizes_list)
                        new_enemy.image = pygame.transform.scale(new_enemy.image,(size,size))
                        new_enemy.image = tint_image(new_enemy.image,random.uniform(1.00,360.00))
                        intensity = random.choice([0,1])
                        if intensity == 0:
                            new_enemy.image = darken_image(new_enemy.image,random.uniform(0.00000,0.90000))
                        elif intensity == 1:
                            new_enemy.image = lighten_image(new_enemy.image,random.uniform(0.00000,0.90000))
                            
                        new_enemy.image = saturation(new_enemy.image,random.randint(1,50))
                        new_enemy.image = new_enemy.image.convert_alpha()
                        
                        new_enemy.speed = random.uniform(0.5000,2.000)
                        new_enemy.species = random.randint(1,1000)
                        new_enemy.health = random.randint(1,1000)
                        enemies.add(new_enemy)
                    break
                        
                if enemy.type == enemy.types[22]:
                    enemy.kill()
                    for i in range(random.randint(1,3)):
                        new_enemy = Enemy(enemy.rect.centerx + random.randint(-10,10),enemy.rect.centery + random.randint(-10,10),False,None,None,random.uniform(1,100))
                
                        new_enemy.type = random.choice(new_enemy.types)
                        
                        
                        if new_enemy.type == new_enemy.types[0]:
                            new_enemy.speed = random.randint(1,3)
                        elif new_enemy.type == new_enemy.types[1]:
                            new_enemy.speed = random.randint(1,2)
                        elif new_enemy.type == new_enemy.types[2]:
                            new_enemy.speed = random.randint(7,10)
                        elif new_enemy.type == new_enemy.types[3]:
                            new_enemy.speed = 1
                        elif new_enemy.type == new_enemy.types[4]:
                            new_enemy.speed = 1
                        elif new_enemy.type == new_enemy.types[5]:
                            new_enemy.speed = 2
                        elif new_enemy.type == new_enemy.types[6]:
                            new_enemy.speed = 3.5
                        elif new_enemy.type == new_enemy.types[7]:
                            new_enemy.speed = 1
                        elif new_enemy.type == new_enemy.types[8]:
                            new_enemy.speed = 2.5
                        elif new_enemy.type == new_enemy.types[9]:
                            new_enemy.speed = 5
                        elif new_enemy.type == new_enemy.types[10]:
                            new_enemy.speed = 6
                        elif new_enemy.type == new_enemy.types[11]:
                            new_enemy.speed = 4
                        elif new_enemy.type == new_enemy.types[12]:
                            new_enemy.speed = random.randint(1,3)
                        elif new_enemy.type == new_enemy.types[13]:
                            new_enemy.speed = random.randint(1,5)
                        elif new_enemy.type == new_enemy.types[14]:
                            new_enemy.speed = random.randint(3,7)
                        elif new_enemy.type == new_enemy.types[15]:
                            new_enemy.speed = 1
                        elif new_enemy.type == new_enemy.types[16]:
                            new_enemy.speed = random.randint(9,13)
                        elif new_enemy.type == new_enemy.types[17]:
                            new_enemy.speed = random.randint(3,5)
                        elif new_enemy.type == new_enemy.types[18]:
                            new_enemy.speed = random.randint(2,6)
                        elif new_enemy.type == new_enemy.types[19]:
                            new_enemy.speed = random.uniform(1.000,3.000)
                        elif new_enemy.type == new_enemy.types[20] or new_enemy.type == new_enemy.types[21]:
                            new_enemy.speed = random.uniform(0.1000,0.3000)
                            new_enemy.speed_mutated = None
                            
        
        
                        if new_enemy.type != new_enemy.types[20] and new_enemy.type != new_enemy.types[21] :
                            
                            
                            if new_enemy.speed_mutated == True:
                                new_enemy.speed = new_enemy.speed*(2+((new_enemy.speed_mutations.index(new_enemy.speed_mutation)+1)*0.1))
                        else:
                            new_enemy.speed_mutated = None
                            new_enemy.speed_mutation = None
                            
                            new_enemy.speed = random.uniform(0.1000,0.3000)
            
                
                        if new_enemy.type == new_enemy.types[0]:
                            new_enemy.image_list = [

                            
                                pygame.transform.scale(
                                    pygame.image.load(f'enemy images/enemy{i}.WebP').convert_alpha(), (int(new_enemy.size), int(new_enemy.size))
                                )
                                for i in range(16)
                            ]
                        if new_enemy.type == new_enemy.types[1]:
                            
                            new_enemy.crawler_image_list = [
                            
                                
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(f'enemy images/crawler_images/costume{i}.png').convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(2,21)
                                ]
                        if new_enemy.type == new_enemy.types[2]:
                            
                            new_enemy.darkbot_image_list = [
                                
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/darkest_bot_images/costume{i}.png'
                                    ).convert_alpha(),
                                    (new_enemy.size,new_enemy.size)
                                ) for i in range(1,20)]
                        if new_enemy.type == new_enemy.types[3]:
                            
                            new_enemy.detonator_images_list = [
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/detonator_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,20)]
                        if new_enemy.type == new_enemy.types[4]:
                            
                            new_enemy.droid_images_list =[
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/droid_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,50)]
                        if new_enemy.type == new_enemy.types[5]:
                            
                            new_enemy.float_images_list = [

                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/float_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,40)]
                        if new_enemy.type == new_enemy.types[6]:
                            
                            new_enemy.glacier_images_list = [
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/glacier_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,20)]
                        if new_enemy.type == new_enemy.types[7]:
                            
                            new_enemy.guardian_images_list = [
                                
                            
                            

                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/guardian_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,10)
                            ]
                        if new_enemy.type == new_enemy.types[8]:
                            
                            new_enemy.hover_images_list = [
                                
                            
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/hover_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,63)]
                        if new_enemy.type == new_enemy.types[9]:
                            
                            new_enemy.sentryt1_images_list = [
                            
                    
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/player_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,79)]
                        if new_enemy.type == new_enemy.types[10]:
                            
                            new_enemy.sentryt2_images_list = [
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/player_images/skin{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,266)]
                        if new_enemy.type == new_enemy.types[11]:
                            
                            new_enemy.icicles_images_list = [
                            
                        
                            pygame.transform.scale(
                                pygame.image.load(
                                    f'enemy images/icicle_images/costume{i}.png'
                                ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,20)]
                        if new_enemy.type == new_enemy.types[12]:
                            
                            new_enemy.bound_images_list = [
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/meatshield_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(2,218)]
                        if new_enemy.type == new_enemy.types[13]:
                            
                            new_enemy.anthro_images_list = [
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/special_enemy_t1_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(2,209)]
                        if new_enemy.type == new_enemy.types[14]:
                            
                            new_enemy.proto_images_list = [
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/proto_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,76)]
                        if new_enemy.type == new_enemy.types[15]:
                            
                            new_enemy.haulbot_images_list = [
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/haulbot_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,20)]
                        if new_enemy.type == new_enemy.types[16]:
                            new_enemy.darkbotmk2_images_list = [
                                
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/darkbotmk2_images/costume{i} (1).png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size))
                                for i in range(1,20)
                            ]
                            new_enemy.darkbotmk2_images_list.extend(
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/darkbotmk2_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size))
                                for i in range(21,30)
                            )
                        if new_enemy.type == new_enemy.types[17]:
                            new_enemy.bound2_images_list = []
                            bound2_path = 'enemy images/bound2_images'
                            for filename in os.listdir(bound2_path):
                                if filename.lower().endswith('.png'):
                                    bound2_image_path = os.path.join(bound2_path,filename)
                                    image = pygame.transform.scale(pygame.image.load(bound2_image_path).convert_alpha(),(new_enemy.size,new_enemy.size))
                                    new_enemy.bound2_images_list.append(image)
                
                        if new_enemy.type == new_enemy.types[18]:
                            new_enemy.crystalloid_images_list = []
                            crystalloid_path = 'enemy images/crystalloid_images'
                            for filename in os.listdir(crystalloid_path):
                                if filename.lower().endswith('.png'):
                                    crystalloid_image_path = os.path.join(crystalloid_path,filename)
                                    image = pygame.transform.scale(pygame.image.load(crystalloid_image_path).convert_alpha(),(new_enemy.size,new_enemy.size))
                                    new_enemy.crystalloid_images_list.append(image)
                        if new_enemy.type == new_enemy.types[19]:
                            new_enemy.dripstoneling_images_list = []
                            dripstoneling_path = 'enemy images/dripstoneling_images'
                            for filename in os.listdir(dripstoneling_path):
                                if filename.lower().endswith('.png'):
                                    dripstoneling_image_path = os.path.join(dripstoneling_path,filename)
                                    image = pygame.transform.scale(pygame.image.load(dripstoneling_image_path).convert_alpha(),(new_enemy.size,new_enemy.size))
                                    new_enemy.dripstoneling_images_list.append(image)
                                    
                        if new_enemy.type == new_enemy.types[20]:
                            new_enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/bug_images/bug.png').convert_alpha(),(new_enemy.size,new_enemy.size))

                        if new_enemy.type == new_enemy.types[21]:
                            new_enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/glitch_images/glitch.png').convert_alpha(),(new_enemy.size,new_enemy.size))
                            
                        if new_enemy.type == new_enemy.types[22]:
                            new_enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/error_images/error.png').convert_alpha(),(new_enemy.size,new_enemy.size))

                  

            
              
                        if new_enemy.type == new_enemy.types[0]:
                            new_enemy.species = random.choice(new_enemy.image_list)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.variant = new_enemy.image_list.index(new_enemy.species)
                
                
        
                        elif new_enemy.type == new_enemy.types[1]:
                            new_enemy.species= random.choice(new_enemy.crawler_image_list)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            new_enemy.variant = new_enemy.crawler_image_list.index(new_enemy.species)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        
                        
                        elif new_enemy.type == new_enemy.types[2]:
                            new_enemy.species = random.choice(new_enemy.darkbot_image_list)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.variant = new_enemy.darkbot_image_list.index(new_enemy.species)
                        elif new_enemy.type == new_enemy.types[3]:
                            new_enemy.species = random.choice(new_enemy.detonator_images_list)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.variant = new_enemy.detonator_images_list.index(new_enemy.species)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                    
                        elif new_enemy.type == new_enemy.types[4]:
                            new_enemy.species = random.choice(new_enemy.droid_images_list)
                            new_enemy.variant = new_enemy.droid_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        
                        elif new_enemy.type == new_enemy.types[5]:
                            new_enemy.species = random.choice(new_enemy.float_images_list)
                            new_enemy.variant = new_enemy.float_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                
                        elif new_enemy.type == new_enemy.types[6]:
                            
                            new_enemy.species = random.choice(new_enemy.glacier_images_list)
                            new_enemy.variant = new_enemy.glacier_images_list.index(new_enemy.species)
                            
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                        elif new_enemy.type == new_enemy.types[7]:
                            new_enemy.species = random.choice(new_enemy.guardian_images_list)
                            new_enemy.variant = new_enemy.guardian_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                    
                        elif new_enemy.type == new_enemy.types[8]:
                            new_enemy.species = random.choice(new_enemy.hover_images_list)
                            new_enemy.variant = new_enemy.hover_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                            
                            
                        elif new_enemy.type == new_enemy.types[9]:
                            new_enemy.species = random.choice(new_enemy.sentryt1_images_list)
                            new_enemy.variant = new_enemy.sentryt1_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        elif new_enemy.type == new_enemy.types[10]:
                            new_enemy.species = random.choice(new_enemy.sentryt2_images_list)
                            new_enemy.variant = new_enemy.sentryt2_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                            
                        elif new_enemy.type == new_enemy.types[11]:
                            new_enemy.species = random.choice(new_enemy.icicles_images_list)
                            new_enemy.variant = new_enemy.icicles_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                        elif new_enemy.type == new_enemy.types[12]:
                            
                            new_enemy.species = random.choice(new_enemy.bound_images_list)
                            new_enemy.variant = new_enemy.bound_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        elif new_enemy.type == new_enemy.types[13]:
                            new_enemy.species = random.choice(new_enemy.anthro_images_list)
                            new_enemy.variant = new_enemy.anthro_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        elif new_enemy.type == new_enemy.types[14]:
                            new_enemy.species = random.choice(new_enemy.proto_images_list)
                            new_enemy.variant = new_enemy.proto_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        elif new_enemy.type == new_enemy.types[15]:
                            new_enemy.species = random.choice(new_enemy.haulbot_images_list)
                            new_enemy.variant = new_enemy.haulbot_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        elif new_enemy.type == new_enemy.types[16]:
                            new_enemy.species = random.choice(new_enemy.darkbotmk2_images_list)
                            new_enemy.variant = new_enemy.darkbotmk2_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                        elif new_enemy.type == new_enemy.types[17]:
                            new_enemy.species = random.choice(new_enemy.bound2_images_list)
                            new_enemy.variant = new_enemy.bound2_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        elif new_enemy.type == new_enemy.types[18]:
                            new_enemy.species = random.choice(new_enemy.crystalloid_images_list)
                            new_enemy.variant = new_enemy.crystalloid_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        elif new_enemy.type == new_enemy.types[19]:
                            new_enemy.species = random.choice(new_enemy.dripstoneling_images_list)
                            new_enemy.variant = new_enemy.dripstoneling_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(new_enemy.image.convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                                
                        elif new_enemy.type == new_enemy.types[20] or new_enemy.type == new_enemy.types[21] or new_enemy.type == new_enemy.types[22] or new_enemy.type == new_enemy.types[23] or new_enemy.type == new_enemy.types[24]:
                            new_enemy.species = 1
                            new_enemy.variant = 1
                        elif new_enemy.type == new_enemy.types[20]:
                            new_enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/bug_images/bug.png').convert_alpha(),(new_enemy.size,new_enemy.size))
                        elif new_enemy.type == new_enemy.types[21]:
                            new_enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/glitch_images/glitch.png').convert_alpha(),(new_enemy.size,new_enemy.size))
                        elif new_enemy.type == new_enemy.types[22]:
                            new_enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/error_images/error.png').convert_alpha(),(new_enemy.size,new_enemy.size))
                        elif new_enemy.type == new_enemy.types[23]:
                            new_enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/critical_error_images/critical_error.png').convert_alpha(),(new_enemy.size,new_enemy.size))
                        elif new_enemy.type == new_enemy.types[24]:
                            new_enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/crash_images/crash.png').convert_alpha(),(new_enemy.size,new_enemy.size))
                            
                            
                            
                        
                            
                        new_enemy.image = pygame.transform.scale(new_enemy.image.convert_alpha(),(new_enemy.size,new_enemy.size))
                        if new_enemy.type == new_enemy.types[0]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.image_list.index(new_enemy.species) + 1.5 
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[1]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.crawler_image_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[2]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.darkbot_image_list.index(new_enemy.species) + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[3]:
                            #dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.detonator_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            dmgvar1 = 100
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[4]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.droid_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[5]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.float_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[6]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.glacier_images_list.index(new_enemy.species) + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[7]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.guardian_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[8]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.hover_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[9]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.sentryt1_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[10]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.sentryt2_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[11]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.icicles_images_list.index(new_enemy.species) + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[12]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.bound_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[13]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.anthro_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                            
                        elif new_enemy.type == new_enemy.types[14]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.proto_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[15]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.haulbot_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[16]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.darkbotmk2_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[17]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.bound2_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[18]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.crystalloid_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[19]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.dripstoneling_images_list.index(new_enemy.species)*3
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[20] or new_enemy.type ==  new_enemy.types[21] or new_enemy.type == new_enemy.types[22] or new_enemy.type == new_enemy.types[23] or new_enemy.type == new_enemy.types[24]:
                            dmgvar1 = 1
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        
                        
        
        
     
        
     

                        
                        
                        
                        
                        
                        
                        
                            
                        enemies.add(new_enemy)
                 
                    break
                        
                        
                    
                
                
                        
                   
                else:
                    enemy.kill()
                    kills += 1
    
                
    elif player.selected_attack == 2:
        
        for enemy in pygame.sprite.groupcollide(enemies, bullets, False,False): 
            
            if enemy.type != enemy.types[20]  and enemy.type != enemy.types[21] and enemy.type != enemy.types[22] and enemy.type != enemy.types[23] :
                
                enemy.health -= (10 + (weapon_ID*0.01 + bullet_type*0.01)*0.005* LVL*5)/100
                enemy.hit()
            else:
                
                enemy.health -= 9999
                
                #enemy.health -= 9999999999999 
                
           
                    
            score += 1 + weapon_ID/1000
            limit -= 1 + weapon_ID/1000
            
            if enemy.health <= 0:
                if enemy.chance ==1:
                    for i in range(1,4):
                        food = Food(enemy.rect.x+random.randint(-10,10),enemy.rect.y+random.randint(-10,10))
                        foods.add(food)
                    enemy.kill()
                    bullet.kill()
                    
                if enemy.material_chance == 1:
                    material = Material(enemy.rect.x,enemy.rect.y)
                    materials.add(material)
                if enemy.pet_drop_chance == 5:
                    for i in range(random.randint(1,5)):
                        pet = Pet(enemy.rect.x+random.randint(-10,10),enemy.rect.y+random.randint(-10,10))
                        pets.add(pet)
                    enemy.kill()
                    bullet.kill()
                if enemy.deathsplit_mutated == True:
                    for i in range(enemy.split_num):
                        enemy.kill()
                        enemy = Enemy(enemy.rect.centerx + random.randint(-10,10),enemy.rect.centery + random.randint(-10,10),False,None,None,random.uniform(1,100))
                        enemies.add(enemy)
                    bullet.kill()
                    break
                
                if enemy.type == enemy.types[21]:
                    player_health -= 20
                    
                    break
                if enemy.type == enemy.types[23]:
                    enemy.kill()
                    for i in range(random.randint(1,3)):
                        new_enemy = Enemy(enemy.rect.centerx + random.randint(-10,10),enemy.rect.centery + random.randint(-10,10),False,None,None,random.uniform(1,100))
                        new_enemy.type = random.choice(new_enemy.types[random.randint(0,24)])
                        new_enemy.image = random.choice(all_images)
                        sizes_list = [10,20,30,40,50,60,70]
                        size = random.choice(sizes_list)
                        new_enemy.image = pygame.transform.scale(new_enemy.image,(size,size))
                        new_enemy.image = tint_image(new_enemy.image,random.uniform(1.00,360.00))
                        intensity = random.choice([0,1])
                        if intensity == 0:
                            new_enemy.image = darken_image(new_enemy.image,random.uniform(0.00000,0.90000))
                        elif intensity == 1:
                            new_enemy.image = lighten_image(new_enemy.image,random.uniform(0.00000,0.90000))
                            
                        new_enemy.image = saturation(new_enemy.image,random.randint(1,50))
                        new_enemy.image = new_enemy.image.convert_alpha()
                        
                        new_enemy.speed = random.uniform(0.5000,2.000)
                        new_enemy.species = random.randint(1,1000)
                        new_enemy.health = random.randint(1,1000)
                        enemies.add(new_enemy)
                    break
                if enemy.type == enemy.types[22]:
                    enemy.kill()
                    for i in range(random.randint(1,3)):
                        new_enemy = Enemy(enemy.rect.centerx + random.randint(-10,10),enemy.rect.centery + random.randint(-10,10),False,None,None,random.uniform(1,100))
                        
                        new_enemy.type = new_enemy.types[random.randint(0,24)]
                        
                        
                        if new_enemy.type == new_enemy.types[0]:
                            new_enemy.speed = random.randint(1,3)
                        elif new_enemy.type == new_enemy.types[1]:
                            new_enemy.speed = random.randint(1,2)
                        elif new_enemy.type == new_enemy.types[2]:
                            new_enemy.speed = random.randint(7,10)
                        elif new_enemy.type == new_enemy.types[3]:
                            new_enemy.speed = 1
                        elif new_enemy.type == new_enemy.types[4]:
                            new_enemy.speed = 1
                        elif new_enemy.type == new_enemy.types[5]:
                            new_enemy.speed = 2
                        elif new_enemy.type == new_enemy.types[6]:
                            new_enemy.speed = 3.5
                        elif new_enemy.type == new_enemy.types[7]:
                            new_enemy.speed = 1
                        elif new_enemy.type == new_enemy.types[8]:
                            new_enemy.speed = 2.5
                        elif new_enemy.type == new_enemy.types[9]:
                            new_enemy.speed = 5
                        elif new_enemy.type == new_enemy.types[10]:
                            new_enemy.speed = 6
                        elif new_enemy.type == new_enemy.types[11]:
                            new_enemy.speed = 4
                        elif new_enemy.type == new_enemy.types[12]:
                            new_enemy.speed = random.randint(1,3)
                        elif new_enemy.type == new_enemy.types[13]:
                            new_enemy.speed = random.randint(1,5)
                        elif new_enemy.type == new_enemy.types[14]:
                            new_enemy.speed = random.randint(3,7)
                        elif new_enemy.type == new_enemy.types[15]:
                            new_enemy.speed = 1
                        elif new_enemy.type == new_enemy.types[16]:
                            new_enemy.speed = random.randint(9,13)
                        elif new_enemy.type == new_enemy.types[17]:
                            new_enemy.speed = random.randint(3,5)
                        elif new_enemy.type == new_enemy.types[18]:
                            new_enemy.speed = random.randint(2,6)
                        elif new_enemy.type == new_enemy.types[19]:
                            new_enemy.speed = random.uniform(1.000,3.000)
                        elif new_enemy.type == new_enemy.types[20] or new_enemy.type == new_enemy.types[21]:
                            new_enemy.speed = random.uniform(0.1000,0.3000)
                            new_enemy.speed_mutated = None
                            
        
        
                        if new_enemy.type != new_enemy.types[20] and new_enemy.type != new_enemy.types[21] :
                            
                            
                            if new_enemy.speed_mutated == True:
                                new_enemy.speed = new_enemy.speed*(2+((new_enemy.speed_mutations.index(new_enemy.speed_mutation)+1)*0.1))
                        else:
                            new_enemy.speed_mutated = None
                            new_enemy.speed_mutation = None
                            
                            new_enemy.speed = random.uniform(0.1000,0.3000)
            
                
                        if new_enemy.type == new_enemy.types[0]:
                            new_enemy.image_list = [

                            
                                pygame.transform.scale(
                                    pygame.image.load(f'enemy images/enemy{i}.WebP').convert_alpha(), (int(new_enemy.size), int(new_enemy.size))
                                )
                                for i in range(16)
                            ]
                        if new_enemy.type == new_enemy.types[1]:
                            
                            new_enemy.crawler_image_list = [
                            
                                
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(f'enemy images/crawler_images/costume{i}.png').convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(2,21)
                                ]
                        if new_enemy.type == new_enemy.types[2]:
                            
                            new_enemy.darkbot_image_list = [
                                
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/darkest_bot_images/costume{i}.png'
                                    ).convert_alpha(),
                                    (new_enemy.size,new_enemy.size)
                                ) for i in range(1,20)]
                        if new_enemy.type == new_enemy.types[3]:
                            
                            new_enemy.detonator_images_list = [
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/detonator_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,20)]
                        if new_enemy.type == new_enemy.types[4]:
                            
                            new_enemy.droid_images_list =[
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/droid_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,50)]
                        if new_enemy.type == new_enemy.types[5]:
                            
                            new_enemy.float_images_list = [

                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/float_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,40)]
                        if new_enemy.type == new_enemy.types[6]:
                            
                            new_enemy.glacier_images_list = [
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/glacier_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,20)]
                        if new_enemy.type == new_enemy.types[7]:
                            
                            new_enemy.guardian_images_list = [
                                
                            
                            

                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/guardian_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,10)
                            ]
                        if new_enemy.type == new_enemy.types[8]:
                            
                            new_enemy.hover_images_list = [
                                
                            
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/hover_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,63)]
                        if new_enemy.type == new_enemy.types[9]:
                            
                            new_enemy.sentryt1_images_list = [
                            
                    
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/player_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,79)]
                        if new_enemy.type == new_enemy.types[10]:
                            
                            new_enemy.sentryt2_images_list = [
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/player_images/skin{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,266)]
                        if new_enemy.type == new_enemy.types[11]:
                            
                            new_enemy.icicles_images_list = [
                            
                        
                            pygame.transform.scale(
                                pygame.image.load(
                                    f'enemy images/icicle_images/costume{i}.png'
                                ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,20)]
                        if new_enemy.type == new_enemy.types[12]:
                            
                            new_enemy.bound_images_list = [
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/meatshield_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(2,218)]
                        if new_enemy.type == new_enemy.types[13]:
                            
                            new_enemy.anthro_images_list = [
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/special_enemy_t1_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(2,209)]
                        if new_enemy.type == new_enemy.types[14]:
                            
                            new_enemy.proto_images_list = [
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/proto_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,76)]
                        if new_enemy.type == new_enemy.types[15]:
                            
                            new_enemy.haulbot_images_list = [
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/haulbot_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,20)]
                        if new_enemy.type == new_enemy.types[16]:
                            new_enemy.darkbotmk2_images_list = [
                                
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/darkbotmk2_images/costume{i} (1).png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size))
                                for i in range(1,20)
                            ]
                            new_enemy.darkbotmk2_images_list.extend(
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/darkbotmk2_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size))
                                for i in range(21,30)
                            )
                        if new_enemy.type == new_enemy.types[17]:
                            new_enemy.bound2_images_list = []
                            bound2_path = 'enemy images/bound2_images'
                            for filename in os.listdir(bound2_path):
                                if filename.lower().endswith('.png'):
                                    bound2_image_path = os.path.join(bound2_path,filename)
                                    image = pygame.transform.scale(pygame.image.load(bound2_image_path).convert_alpha(),(new_enemy.size,new_enemy.size))
                                    new_enemy.bound2_images_list.append(image)
                
                        if new_enemy.type == new_enemy.types[18]:
                            new_enemy.crystalloid_images_list = []
                            crystalloid_path = 'enemy images/crystalloid_images'
                            for filename in os.listdir(crystalloid_path):
                                if filename.lower().endswith('.png'):
                                    crystalloid_image_path = os.path.join(crystalloid_path,filename)
                                    image = pygame.transform.scale(pygame.image.load(crystalloid_image_path).convert_alpha(),(new_enemy.size,new_enemy.size))
                                    new_enemy.crystalloid_images_list.append(image)
                        if new_enemy.type == new_enemy.types[19]:
                            new_enemy.dripstoneling_images_list = []
                            dripstoneling_path = 'enemy images/dripstoneling_images'
                            for filename in os.listdir(dripstoneling_path):
                                if filename.lower().endswith('.png'):
                                    dripstoneling_image_path = os.path.join(dripstoneling_path,filename)
                                    image = pygame.transform.scale(pygame.image.load(dripstoneling_image_path).convert_alpha(),(new_enemy.size,new_enemy.size))
                                    new_enemy.dripstoneling_images_list.append(image)
                                    
                        if new_enemy.type == new_enemy.types[20]:
                            new_enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/bug_images/bug.png').convert_alpha(),(new_enemy.size,new_enemy.size))

                        if new_enemy.type == new_enemy.types[21]:
                            new_enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/glitch_images/glitch.png').convert_alpha(),(new_enemy.size,new_enemy.size))
                            
                        if new_enemy.type == new_enemy.types[22]:
                            new_enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/error_images/error.png').convert_alpha(),(new_enemy.size,new_enemy.size))

                  

            
              
                        if new_enemy.type == new_enemy.types[0]:
                            new_enemy.species = random.choice(new_enemy.image_list)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.variant = new_enemy.image_list.index(new_enemy.species)
                
                
        
                        elif new_enemy.type == new_enemy.types[1]:
                            new_enemy.species= random.choice(new_enemy.crawler_image_list)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            new_enemy.variant = new_enemy.crawler_image_list.index(new_enemy.species)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        
                        
                        elif new_enemy.type == new_enemy.types[2]:
                            new_enemy.species = random.choice(new_enemy.darkbot_image_list)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.variant = new_enemy.darkbot_image_list.index(new_enemy.species)
                        elif new_enemy.type == new_enemy.types[3]:
                            new_enemy.species = random.choice(new_enemy.detonator_images_list)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.variant = new_enemy.detonator_images_list.index(new_enemy.species)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                    
                        elif new_enemy.type == new_enemy.types[4]:
                            new_enemy.species = random.choice(new_enemy.droid_images_list)
                            new_enemy.variant = new_enemy.droid_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        
                        elif new_enemy.type == new_enemy.types[5]:
                            new_enemy.species = random.choice(new_enemy.float_images_list)
                            new_enemy.variant = new_enemy.float_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                
                        elif new_enemy.type == new_enemy.types[6]:
                            
                            new_enemy.species = random.choice(new_enemy.glacier_images_list)
                            new_enemy.variant = new_enemy.glacier_images_list.index(new_enemy.species)
                            
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                        elif new_enemy.type == new_enemy.types[7]:
                            new_enemy.species = random.choice(new_enemy.guardian_images_list)
                            new_enemy.variant = new_enemy.guardian_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                    
                        elif new_enemy.type == new_enemy.types[8]:
                            new_enemy.species = random.choice(new_enemy.hover_images_list)
                            new_enemy.variant = new_enemy.hover_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                            
                            
                        elif new_enemy.type == new_enemy.types[9]:
                            new_enemy.species = random.choice(new_enemy.sentryt1_images_list)
                            new_enemy.variant = new_enemy.sentryt1_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        elif new_enemy.type == new_enemy.types[10]:
                            new_enemy.species = random.choice(new_enemy.sentryt2_images_list)
                            new_enemy.variant = new_enemy.sentryt2_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                            
                        elif new_enemy.type == new_enemy.types[11]:
                            new_enemy.species = random.choice(new_enemy.icicles_images_list)
                            new_enemy.variant = new_enemy.icicles_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                        elif new_enemy.type == new_enemy.types[12]:
                            
                            new_enemy.species = random.choice(new_enemy.bound_images_list)
                            new_enemy.variant = new_enemy.bound_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        elif new_enemy.type == new_enemy.types[13]:
                            new_enemy.species = random.choice(new_enemy.anthro_images_list)
                            new_enemy.variant = new_enemy.anthro_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        elif new_enemy.type == new_enemy.types[14]:
                            new_enemy.species = random.choice(new_enemy.proto_images_list)
                            new_enemy.variant = new_enemy.proto_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        elif new_enemy.type == new_enemy.types[15]:
                            new_enemy.species = random.choice(new_enemy.haulbot_images_list)
                            new_enemy.variant = new_enemy.haulbot_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        elif new_enemy.type == new_enemy.types[16]:
                            new_enemy.species = random.choice(new_enemy.darkbotmk2_images_list)
                            new_enemy.variant = new_enemy.darkbotmk2_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                        elif new_enemy.type == new_enemy.types[17]:
                            new_enemy.species = random.choice(new_enemy.bound2_images_list)
                            new_enemy.variant = new_enemy.bound2_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        elif new_enemy.type == new_enemy.types[18]:
                            new_enemy.species = random.choice(new_enemy.crystalloid_images_list)
                            new_enemy.variant = new_enemy.crystalloid_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        elif new_enemy.type == new_enemy.types[19]:
                            new_enemy.species = random.choice(new_enemy.dripstoneling_images_list)
                            new_enemy.variant = new_enemy.dripstoneling_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(new_enemy.image.convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                                
                        elif new_enemy.type == new_enemy.types[20] or new_enemy.type == new_enemy.types[21] or new_enemy.type == new_enemy.types[22] or new_enemy.type == new_enemy.types[23]:
                            new_enemy.species = 1
                            new_enemy.variant = 1
                        elif new_enemy.type == new_enemy.types[20]:
                            new_enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/bug_images/bug.png').convert_alpha(),(new_enemy.size,new_enemy.size))
                        elif new_enemy.type == new_enemy.types[21]:
                            new_enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/glitch_images/glitch.png').convert_alpha(),(new_enemy.size,new_enemy.size))
                        elif new_enemy.type == new_enemy.types[22]:
                            new_enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/error_images/error.png').convert_alpha(),(new_enemy.size,new_enemy.size))
                        elif new_enemy.type == new_enemy.types[23]:
                            new_enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/critical_error_images/critical_error.png').convert_alpha(),(new_enemy.size,new_enemy.size))
                        
                            
                        new_enemy.image = pygame.transform.scale(new_enemy.image.convert_alpha(),(new_enemy.size,new_enemy.size))
                        if new_enemy.type == new_enemy.types[0]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.image_list.index(new_enemy.species) + 1.5 
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[1]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.crawler_image_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[2]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.darkbot_image_list.index(new_enemy.species) + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[3]:
                            #dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.detonator_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            dmgvar1 = 100
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[4]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.droid_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[5]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.float_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[6]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.glacier_images_list.index(new_enemy.species) + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[7]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.guardian_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[8]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.hover_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[9]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.sentryt1_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[10]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.sentryt2_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[11]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.icicles_images_list.index(new_enemy.species) + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[12]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.bound_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[13]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.anthro_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                            
                        elif new_enemy.type == new_enemy.types[14]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.proto_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[15]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.haulbot_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[16]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.darkbotmk2_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[17]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.bound2_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[18]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.crystalloid_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[19]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.dripstoneling_images_list.index(new_enemy.species)*3
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[20] or new_enemy.type ==  new_enemy.types[21] or new_enemy.type == new_enemy.types[22] or new_enemy.type == new_enemy.types[23] or new_enemy.type == new_enemy.types[24]:
                            dmgvar1 = 1
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        
        
        
     
        
     

                        if new_enemy.type in new_enemy.types:
                        
                            if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                            elif new_enemy.type == new_enemy.types[3]:
                                new_enemy.health = dmgvar1
                            elif new_enemy.type == new_enemy.types[20]:
                                new_enemy.health = 0.00000000000001
                        
                        
                        
                        
                        
                        
                            
                        enemies.add(new_enemy)
                 
                    break
                    
                if enemy.variant_mutated == True:
                    score_added = enemy.types.index(enemy.type) + bullet_type*weapon_ID*LVL*enemy.variant_mutation_multiplier
                    score += score_added
                    limit -= score_added
                    enemy.kill()
                    bullet.kill()
                    kills += 1
                else:
                    
                    enemy.kill()
                    bullet.kill()
                    kills += 1
                    
                    
                    
    for enemy in pygame.sprite.groupcollide(enemies, slashes, False,False): 
            
            if enemy.type !=enemy.types[20] and enemy.type != enemy.types[21] and enemy.type != enemy.types[22] and enemy.type != enemy.types[23] :
                
                enemy.health -= ((player.selected_closeweapon*0.005/5) + (slash_type+1)*0.001*(LVL+1)/(LVL+1)*5)/2
            else:
               
                enemy.health -= 9999
           
                #enemy.health -= 9999999999999 
    
            slash.health -= 50
            
           
            score += 1 + weapon_ID/1000
            limit -= 1 + weapon_ID/1000
            
            if enemy.health <= 0:
                if enemy.material_chance == 1:
                    material = Material(enemy.rect.x,enemy.rect.y)
                    materials.add(material)
                if enemy.chance  ==1:
                    for i in range(1,10):
                        food = Food(enemy.rect.x+random.randint(-10,10),enemy.rect.y+random.randint(-10,10))
                        foods.add(food)
                if enemy.pet_drop_chance == 5:
                    for i in range(random.randint(1,5)):
                        pet = Pet(enemy.rect.x+random.randint(-10,10),enemy.rect.y+random.randint(-10,10))
                        pets.add(pet)
                if enemy.rare == True and enemy.rarity != None and enemy.rare_level != None:       
                              
                    score_added =enemy.rarity*10**-(len(str(enemy.rarity))-3)*5
                    limit -= enemy.rarity*10**-(len(str(enemy.rarity))-3)*5
                    
                    
                    score += score_added
                    print(f'{score_added},rarity:{enemy.rarity}')
                if enemy.mineral_mutation == True and enemy.rare != None and enemy.rare_level != None:
                    score_added =enemy.rarity*10**-(len(str(enemy.rarity))-3)*5
                    score += score_added + enemy.minerals_list.index(enemy.mineral_name_true)/10 + enemy.colour_list.index(enemy.full_color_name)/10
                    limit -= score_added + enemy.minerals_list.index(enemy.mineral_name_true)/10 + enemy.colour_list.index(enemy.full_color_name)/10
                elif enemy.mineral_mutation == True:
                    score += enemy.minerals_list.index(enemy.mineral_name_true)/10 + enemy.colour_list.index(enemy.full_color_name)/10 
                    limit -= enemy.minerals_list.index(enemy.mineral_name_true)/10 + enemy.colour_list.index(enemy.full_color_name)/10
                    if enemy.mineral_quality_mutation_chance == 8:
                        score += enemy.minerals_list.index(enemy.mineral_name_true)/10 + enemy.colour_list.index(enemy.full_color_name)/10 + enemy.mineral_quality_mutations.index(enemy.mineral_quality_mutation)
                        limit -= enemy.minerals_list.index(enemy.mineral_name_true)/10 + enemy.colour_list.index(enemy.full_color_name)/10 + enemy.mineral_quality_mutations.index(enemy.mineral_quality_mutation)
                if enemy.variant_mutated == True:
                    score_added = enemy.types.index(enemy.type) + bullet_type*weapon_ID*LVL*enemy.variant_mutation_multiplier
                    score += score_added
                    limit -= score_added
                  
                else:
                    score_added = enemy.types.index(enemy.type) + bullet_type*weapon_ID*LVL
                    score += score_added
                    limit -= score_added
                    print(f'{score_added},rarity:{enemy.rarity}')
                    
                if enemy.deathsplit_mutated == True:
                    for i in range(enemy.split_num):
                        enemy.kill()
                        enemy = Enemy(enemy.rect.centerx + random.randint(-10,10),enemy.rect.centery + random.randint(-10,10),False,None,None,random.uniform(1,100))
                        enemies.add(enemy)
                    kills += 1
                    break
                        
                   
                else:
                    enemy.kill()
                    kills += 1
                    
                if enemy.type == enemy.types[21]:
                    player_health -= 20
                
                
                    
                    break
                
                if enemy.type == enemy.types[23]:
                    enemy.kill()
                    for i in range(random.randint(1,3)):
                        new_enemy = Enemy(enemy.rect.centerx + random.randint(-10,10),enemy.rect.centery + random.randint(-10,10),False,None,None,random.uniform(1,100))
                        new_enemy.type = random.choice(new_enemy.types)
                        new_enemy.image = random.choice(all_images)
                        sizes_list = [10,20,30,40,50,60,70]
                        size = random.choice(sizes_list)
                        new_enemy.image = pygame.transform.scale(new_enemy.image,(size,size))
                        new_enemy.image = tint_image(new_enemy.image,random.uniform(1.00,360.00))
                        intensity = random.choice([0,1])
                        if intensity == 0:
                            new_enemy.image = darken_image(new_enemy.image,random.uniform(0.00000,0.90000))
                        elif intensity == 1:
                            new_enemy.image = lighten_image(new_enemy.image,random.uniform(0.00000,0.90000))
                            
                        new_enemy.image = saturation(new_enemy.image,random.randint(1,50))
                        new_enemy.image = new_enemy.image.convert_alpha()
                        
                        new_enemy.speed = random.uniform(0.5000,2.000)
                        new_enemy.species = random.randint(1,1000)
                        new_enemy.health = random.randint(1,1000)
                        enemies.add(new_enemy)
                    break
                
                if enemy.type == enemy.types[22]:
                    enemy.kill()
                    for i in range(random.randint(1,3)):
                        new_enemy = Enemy(enemy.rect.centerx + random.randint(-10,10),enemy.rect.centery + random.randint(-10,10),False,None,None,random.uniform(1,100))
                      
                        new_enemy.type = new_enemy.types[random.randint(0,24)]
                        
                        
                        if new_enemy.type == new_enemy.types[0]:
                            new_enemy.speed = random.randint(1,3)
                        elif new_enemy.type == new_enemy.types[1]:
                            new_enemy.speed = random.randint(1,2)
                        elif new_enemy.type == new_enemy.types[2]:
                            new_enemy.speed = random.randint(7,10)
                        elif new_enemy.type == new_enemy.types[3]:
                            new_enemy.speed = 1
                        elif new_enemy.type == new_enemy.types[4]:
                            new_enemy.speed = 1
                        elif new_enemy.type == new_enemy.types[5]:
                            new_enemy.speed = 2
                        elif new_enemy.type == new_enemy.types[6]:
                            new_enemy.speed = 3.5
                        elif new_enemy.type == new_enemy.types[7]:
                            new_enemy.speed = 1
                        elif new_enemy.type == new_enemy.types[8]:
                            new_enemy.speed = 2.5
                        elif new_enemy.type == new_enemy.types[9]:
                            new_enemy.speed = 5
                        elif new_enemy.type == new_enemy.types[10]:
                            new_enemy.speed = 6
                        elif new_enemy.type == new_enemy.types[11]:
                            new_enemy.speed = 4
                        elif new_enemy.type == new_enemy.types[12]:
                            new_enemy.speed = random.randint(1,3)
                        elif new_enemy.type == new_enemy.types[13]:
                            new_enemy.speed = random.randint(1,5)
                        elif new_enemy.type == new_enemy.types[14]:
                            new_enemy.speed = random.randint(3,7)
                        elif new_enemy.type == new_enemy.types[15]:
                            new_enemy.speed = 1
                        elif new_enemy.type == new_enemy.types[16]:
                            new_enemy.speed = random.randint(9,13)
                        elif new_enemy.type == new_enemy.types[17]:
                            new_enemy.speed = random.randint(3,5)
                        elif new_enemy.type == new_enemy.types[18]:
                            new_enemy.speed = random.randint(2,6)
                        elif new_enemy.type == new_enemy.types[19]:
                            new_enemy.speed = random.uniform(1.000,3.000)
                        elif new_enemy.type == new_enemy.types[20] or new_enemy.type == new_enemy.types[21]:
                            new_enemy.speed = random.uniform(0.1000,0.3000)
                            new_enemy.speed_mutated = None
                            
        
        
                        if new_enemy.type != new_enemy.types[20] and new_enemy.type != new_enemy.types[21] :
                            
                            
                            if new_enemy.speed_mutated == True:
                                new_enemy.speed = new_enemy.speed*(2+((new_enemy.speed_mutations.index(new_enemy.speed_mutation)+1)*0.1))
                        else:
                            new_enemy.speed_mutated = None
                            new_enemy.speed_mutation = None
                            
                            new_enemy.speed = random.uniform(0.1000,0.3000)
            
                
                        if new_enemy.type == new_enemy.types[0]:
                            new_enemy.image_list = [

                            
                                pygame.transform.scale(
                                    pygame.image.load(f'enemy images/enemy{i}.WebP').convert_alpha(), (int(new_enemy.size), int(new_enemy.size))
                                )
                                for i in range(16)
                            ]
                        if new_enemy.type == new_enemy.types[1]:
                            
                            new_enemy.crawler_image_list = [
                            
                                
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(f'enemy images/crawler_images/costume{i}.png').convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(2,21)
                                ]
                        if new_enemy.type == new_enemy.types[2]:
                            
                            new_enemy.darkbot_image_list = [
                                
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/darkest_bot_images/costume{i}.png'
                                    ).convert_alpha(),
                                    (new_enemy.size,new_enemy.size)
                                ) for i in range(1,20)]
                        if new_enemy.type == new_enemy.types[3]:
                            
                            new_enemy.detonator_images_list = [
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/detonator_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,20)]
                        if new_enemy.type == new_enemy.types[4]:
                            
                            new_enemy.droid_images_list =[
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/droid_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,50)]
                        if new_enemy.type == new_enemy.types[5]:
                            
                            new_enemy.float_images_list = [

                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/float_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,40)]
                        if new_enemy.type == new_enemy.types[6]:
                            
                            new_enemy.glacier_images_list = [
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/glacier_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,20)]
                        if new_enemy.type == new_enemy.types[7]:
                            
                            new_enemy.guardian_images_list = [
                                
                            
                            

                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/guardian_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,10)
                            ]
                        if new_enemy.type == new_enemy.types[8]:
                            
                            new_enemy.hover_images_list = [
                                
                            
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/hover_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,63)]
                        if new_enemy.type == new_enemy.types[9]:
                            
                            new_enemy.sentryt1_images_list = [
                            
                    
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/player_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,79)]
                        if new_enemy.type == new_enemy.types[10]:
                            
                            new_enemy.sentryt2_images_list = [
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/player_images/skin{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,266)]
                        if new_enemy.type == new_enemy.types[11]:
                            
                            new_enemy.icicles_images_list = [
                            
                        
                            pygame.transform.scale(
                                pygame.image.load(
                                    f'enemy images/icicle_images/costume{i}.png'
                                ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,20)]
                        if new_enemy.type == new_enemy.types[12]:
                            
                            new_enemy.bound_images_list = [
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/meatshield_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(2,218)]
                        if new_enemy.type == new_enemy.types[13]:
                            
                            new_enemy.anthro_images_list = [
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/special_enemy_t1_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(2,209)]
                        if new_enemy.type == new_enemy.types[14]:
                            
                            new_enemy.proto_images_list = [
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/proto_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,76)]
                        if new_enemy.type == new_enemy.types[15]:
                            
                            new_enemy.haulbot_images_list = [
                            
                        
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/haulbot_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size)
                                )for i in range(1,20)]
                        if new_enemy.type == new_enemy.types[16]:
                            new_enemy.darkbotmk2_images_list = [
                                
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/darkbotmk2_images/costume{i} (1).png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size))
                                for i in range(1,20)
                            ]
                            new_enemy.darkbotmk2_images_list.extend(
                                pygame.transform.scale(
                                    pygame.image.load(
                                        f'enemy images/darkbotmk2_images/costume{i}.png'
                                    ).convert_alpha(),(new_enemy.size,new_enemy.size))
                                for i in range(21,30)
                            )
                        if new_enemy.type == new_enemy.types[17]:
                            new_enemy.bound2_images_list = []
                            bound2_path = 'enemy images/bound2_images'
                            for filename in os.listdir(bound2_path):
                                if filename.lower().endswith('.png'):
                                    bound2_image_path = os.path.join(bound2_path,filename)
                                    image = pygame.transform.scale(pygame.image.load(bound2_image_path).convert_alpha(),(new_enemy.size,new_enemy.size))
                                    new_enemy.bound2_images_list.append(image)
                
                        if new_enemy.type == new_enemy.types[18]:
                            new_enemy.crystalloid_images_list = []
                            crystalloid_path = 'enemy images/crystalloid_images'
                            for filename in os.listdir(crystalloid_path):
                                if filename.lower().endswith('.png'):
                                    crystalloid_image_path = os.path.join(crystalloid_path,filename)
                                    image = pygame.transform.scale(pygame.image.load(crystalloid_image_path).convert_alpha(),(new_enemy.size,new_enemy.size))
                                    new_enemy.crystalloid_images_list.append(image)
                        if new_enemy.type == new_enemy.types[19]:
                            new_enemy.dripstoneling_images_list = []
                            dripstoneling_path = 'enemy images/dripstoneling_images'
                            for filename in os.listdir(dripstoneling_path):
                                if filename.lower().endswith('.png'):
                                    dripstoneling_image_path = os.path.join(dripstoneling_path,filename)
                                    image = pygame.transform.scale(pygame.image.load(dripstoneling_image_path).convert_alpha(),(new_enemy.size,new_enemy.size))
                                    new_enemy.dripstoneling_images_list.append(image)
                                    
                        if new_enemy.type == new_enemy.types[20]:
                            new_enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/bug_images/bug.png').convert_alpha(),(new_enemy.size,new_enemy.size))

                        if new_enemy.type == new_enemy.types[21]:
                            new_enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/glitch_images/glitch.png').convert_alpha(),(new_enemy.size,new_enemy.size))
                            
                        if new_enemy.type == new_enemy.types[22]:
                            new_enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/error_images/error.png').convert_alpha(),(new_enemy.size,new_enemy.size))

                  

            
              
                        if new_enemy.type == new_enemy.types[0]:
                            new_enemy.species = random.choice(new_enemy.image_list)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.variant = new_enemy.image_list.index(new_enemy.species)
                
                
        
                        elif new_enemy.type == new_enemy.types[1]:
                            new_enemy.species= random.choice(new_enemy.crawler_image_list)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            new_enemy.variant = new_enemy.crawler_image_list.index(new_enemy.species)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        
                        
                        elif new_enemy.type == new_enemy.types[2]:
                            new_enemy.species = random.choice(new_enemy.darkbot_image_list)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.variant = new_enemy.darkbot_image_list.index(new_enemy.species)
                        elif new_enemy.type == new_enemy.types[3]:
                            new_enemy.species = random.choice(new_enemy.detonator_images_list)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.variant = new_enemy.detonator_images_list.index(new_enemy.species)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                    
                        elif new_enemy.type == new_enemy.types[4]:
                            new_enemy.species = random.choice(new_enemy.droid_images_list)
                            new_enemy.variant = new_enemy.droid_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        
                        elif new_enemy.type == new_enemy.types[5]:
                            new_enemy.species = random.choice(new_enemy.float_images_list)
                            new_enemy.variant = new_enemy.float_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                
                        elif new_enemy.type == new_enemy.types[6]:
                            
                            new_enemy.species = random.choice(new_enemy.glacier_images_list)
                            new_enemy.variant = new_enemy.glacier_images_list.index(new_enemy.species)
                            
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                        elif new_enemy.type == new_enemy.types[7]:
                            new_enemy.species = random.choice(new_enemy.guardian_images_list)
                            new_enemy.variant = new_enemy.guardian_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                    
                        elif new_enemy.type == new_enemy.types[8]:
                            new_enemy.species = random.choice(new_enemy.hover_images_list)
                            new_enemy.variant = new_enemy.hover_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                            
                            
                        elif new_enemy.type == new_enemy.types[9]:
                            new_enemy.species = random.choice(new_enemy.sentryt1_images_list)
                            new_enemy.variant = new_enemy.sentryt1_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        elif new_enemy.type == new_enemy.types[10]:
                            new_enemy.species = random.choice(new_enemy.sentryt2_images_list)
                            new_enemy.variant = new_enemy.sentryt2_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                            
                        elif new_enemy.type == new_enemy.types[11]:
                            new_enemy.species = random.choice(new_enemy.icicles_images_list)
                            new_enemy.variant = new_enemy.icicles_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                        elif new_enemy.type == new_enemy.types[12]:
                            
                            new_enemy.species = random.choice(new_enemy.bound_images_list)
                            new_enemy.variant = new_enemy.bound_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        elif new_enemy.type == new_enemy.types[13]:
                            new_enemy.species = random.choice(new_enemy.anthro_images_list)
                            new_enemy.variant = new_enemy.anthro_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        elif new_enemy.type == new_enemy.types[14]:
                            new_enemy.species = random.choice(new_enemy.proto_images_list)
                            new_enemy.variant = new_enemy.proto_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        elif new_enemy.type == new_enemy.types[15]:
                            new_enemy.species = random.choice(new_enemy.haulbot_images_list)
                            new_enemy.variant = new_enemy.haulbot_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        elif new_enemy.type == new_enemy.types[16]:
                            new_enemy.species = random.choice(new_enemy.darkbotmk2_images_list)
                            new_enemy.variant = new_enemy.darkbotmk2_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                        elif new_enemy.type == new_enemy.types[17]:
                            new_enemy.species = random.choice(new_enemy.bound2_images_list)
                            new_enemy.variant = new_enemy.bound2_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        elif new_enemy.type == new_enemy.types[18]:
                            new_enemy.species = random.choice(new_enemy.crystalloid_images_list)
                            new_enemy.variant = new_enemy.crystalloid_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(tint_image(new_enemy.image,new_enemy.hue).convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                        elif new_enemy.type == new_enemy.types[19]:
                            new_enemy.species = random.choice(new_enemy.dripstoneling_images_list)
                            new_enemy.variant = new_enemy.dripstoneling_images_list.index(new_enemy.species)
                            new_enemy.image = pygame.transform.flip(new_enemy.species,False,False)
                            new_enemy.image = saturation(new_enemy.image.convert_alpha(),new_enemy.saturation)
                            if new_enemy.intensity == 0:
                                new_enemy.image = darken_image(new_enemy.image,new_enemy.darkness)
                            elif new_enemy.intensity == 1:
                                new_enemy.image = lighten_image(new_enemy.image,new_enemy.darkness)
                                
                        elif new_enemy.type == new_enemy.types[20] or new_enemy.type == new_enemy.types[21] or new_enemy.type == new_enemy.types[22] or new_enemy.type == new_enemy.types[23]:
                            new_enemy.species = 1
                            new_enemy.variant = 1
                        elif new_enemy.type == new_enemy.types[20]:
                            new_enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/bug_images/bug.png').convert_alpha(),(new_enemy.size,new_enemy.size))
                        elif new_enemy.type == new_enemy.types[21]:
                            new_enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/glitch_images/glitch.png').convert_alpha(),(new_enemy.size,new_enemy.size))
                        elif new_enemy.type == new_enemy.types[22]:
                            new_enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/error_images/error.png').convert_alpha(),(new_enemy.size,new_enemy.size))
                        elif new_enemy.type == new_enemy.types[23]:
                            new_enemy.image = pygame.transform.scale(pygame.image.load(f'enemy images/critical_error_images/critical_error.png').convert_alpha(),(new_enemy.size,new_enemy.size))
                        
                            
                        new_enemy.image = pygame.transform.scale(new_enemy.image.convert_alpha(),(new_enemy.size,new_enemy.size))
                        if new_enemy.type == new_enemy.types[0]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.image_list.index(new_enemy.species) + 1.5 
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[1]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.crawler_image_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[2]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.darkbot_image_list.index(new_enemy.species) + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[3]:
                            #dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.detonator_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            dmgvar1 = 100
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[4]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.droid_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[5]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.float_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[6]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.glacier_images_list.index(new_enemy.species) + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[7]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.guardian_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[8]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.hover_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[9]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.sentryt1_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[10]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.sentryt2_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[11]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.icicles_images_list.index(new_enemy.species) + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[12]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.bound_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[13]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.anthro_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                            
                        elif new_enemy.type == new_enemy.types[14]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.proto_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[15]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.haulbot_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[16]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.darkbotmk2_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[17]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.bound2_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[18]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.crystalloid_images_list.index(new_enemy.species)*new_enemy.hue*0.05 + 1.5
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[19]:
                            dmgvar1 = new_enemy.types.index(new_enemy.type) + new_enemy.dripstoneling_images_list.index(new_enemy.species)*3
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        elif new_enemy.type == new_enemy.types[20] or new_enemy.type ==  new_enemy.types[21] or new_enemy.type == new_enemy.types[22] or new_enemy.type == new_enemy.types[23] or new_enemy.type == new_enemy.types[24]:
                            dmgvar1 = 1
                            if new_enemy.type in new_enemy.types:
                        
                                if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                    new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                                elif new_enemy.type == new_enemy.types[3]:
                                    new_enemy.health = dmgvar1
                                elif new_enemy.type == new_enemy.types[20]:
                                    new_enemy.health = 0.00000000000001
                                elif new_enemy.type == new_enemy.types[24]:
                                    new_enemy.health = 0.00000000000001
                        
                        
        
        
     
        
     

                        if new_enemy.type in new_enemy.types:
                        
                            if new_enemy.type != new_enemy.types[3] or new_enemy.type != new_enemy.types[20]:
                                
                                new_enemy.health = dmgvar1*new_enemy.size/dmgvar1*3
                            elif new_enemy.type == new_enemy.types[3]:
                                new_enemy.health = dmgvar1
                            elif new_enemy.type == new_enemy.types[20]:
                                new_enemy.health = 0.00000000000001
                        
                        
                        
                        
                        
                        
                            
                        enemies.add(new_enemy)
                 
                    break
                  
                
                    
                    
    
    
    for pet_hatched in pets_hatched:
        score += pet_hatched.score_add 
        limit -= pet_hatched.score_add
        
        
    
    
        
        

        

    # Collision with pla
    # yer
    for enemy in pygame.sprite.spritecollide(player, enemies, False):
        
        if enemy in pygame.sprite.spritecollide(player, enemies, False):
        
    
            if enemy.star_mutation == False:
                player_health -= (enemy.types.index(enemy.type) +enemy.health*0.05)*0.005+(LVL/100)+enemy.types.index(enemy.type)/50
            else:
                
                player_health -=  ((enemy.types.index(enemy.type)*0.005 +enemy.health*0.0005)*0.01+enemy.star_strength*0.05/20)*0.2+(LVL/100)+enemy.types.index(enemy.type)/50
            if enemy.type == enemy.types[3]:
                
                for enemy in pygame.sprite.spritecollide(player, enemies, False):
                    enemy.collided = True
                    
                if enemy.collided == True:
                    player_health -= 2
            if enemy.type == enemy.types[20]:
                
                for enemy in pygame.sprite.spritecollide(player, enemies, False):
                    enemy.collided = True
                    
                if enemy.collided == True:
                    player_health -= 10
                    
            if enemy.type == enemy.types[21]:
                
                for enemy in pygame.sprite.spritecollide(player, enemies, False):
                    enemy.collided = True
                    
                if enemy.collided == True:
                    player_health -= 5
                    
            if enemy.type == enemy.types[22]:
                for enemy in pygame.sprite.spritecollide(player, enemies, False):
                    enemy.collided = True
                    
                if enemy.collided == True:
                    player_health -= 0.1
                    
            if enemy.type == enemy.types[23]:
                for enemy in pygame.sprite.spritecollide(player, enemies, False):
                    enemy.collided = True
                    
                if enemy.collided == True:
                    player_health -= 0.2
            if enemy.type == enemy.types[24]:
                for enemy in pygame.sprite.spritecollide(player,enemies,False):
                    enemy.kill()
                    
                    player_health -= 100
                       
                            
                        
                        
                
                    
                    
            
                    
                    
                    
    
                
    if pygame.sprite.spritecollide(player,pets,False):       
        for pet in pygame.sprite.spritecollide(player,pets,False):
            if pet.activate == False:
                
                pet.activate = True
                print(pet.activate)
                
            
        
        

        
       
    


    
            
            
        
    
    if pygame.sprite.spritecollide(player,foods,True):
        food.heal()

        food.kill()
        
    if pygame.sprite.spritecollide(player,materials,True):
        material.obtain()

        material.kill()
        
    if pygame.sprite.groupcollide(bullets,projectiles,True,True):
        for projectile,bullet in pygame.sprite.groupcollide(bullets,projectiles,True,True):
            projectile.kill()
            bullet.kill()
    if pygame.sprite.spritecollide(player, bosses , False):
        player_health -= (boss.image_list.index(boss.type) +boss.health*0.05)*0.00005
        
        

   
    for boss in pygame.sprite.groupcollide(bosses, bullets, False,False).keys(): 
        if player.selected_attack == 1 or player.selected_attack == 3:
        
            boss.health -= (10 + (weapon_ID*0.01 + bullet_type*0.01)*0.005* LVL*5)/10 
            #boss.health -= 99999999999999999999
        elif player.selected_attack == 2:
            boss.health -= (10 + (weapon_ID*0.01 + bullet_type*0.01)*0.005* LVL*5)/10
            
        

       
        bullet.kill()
        
        if boss.health < 0:
            
            
            
            boss.kill()
            if index == 19:
                final_boss_killed = True
            
            
            for enemy in enemies:
                enemy.kill()
                
            for i in range(random.randint(5,20)):
                food = Food(boss.rect.centerx + random.randint(-20,20),boss.rect.centery + random.randint(-20,20))
                foods.add(food)
            for i in range(random.randint(5,20)):
                pet = Pet(boss.rect.centerx + random.randint(-20,20),boss.rect.centery + random.randint(-20,20))
                pets.add(pet)
            boss_here = False
            score += 10000
            LVL += 1
            limit -= 10000
            
            
                
            
            #rewards
            if stage ==1:
                player.image_list.extend(player.skinpack1)
                player.attack_list.append(2)
                player.guns.extend(player.gunpack1)
                slash_images.extend(slashpack1)
                
               
            if stage == 2:
                player.image_list.extend(player.skinpack2)
                player.attack_list.append(3)
                player.guns.extend(player.gunpack4)
                slash_images.extend(slashpack2)
               
            if stage == 3:
                player.image_list.extend(player.skinpack3)
                player.guns.extend(player.gunpack2)
                slash_images.extend(slashpack3)
            if stage == 4:
                player.image_list.extend(player.skinpack4)
                player.guns.extend(player.gunpack3)
                slash_images.extend(slashpack4)
            if stage ==  5:
                player.image_list.extend(player.skinpack5)
                player.guns.extend(player.gunpack5)
                slash_images.extend(slashpack5)
            if stage == 6:
                player.image_list.extend(player.skinpack6)
                player.guns.extend(player.gunpack6)
                slash_images.extend(slashpack6)
            if stage == 7:
                player.image_list.extend(player.skinpack7)
                player.guns.extend(player.gunpack7)
                slash_images.extend(slashpack7)
            if stage == 8:
                player.image_list.extend(player.skinpack8)
                slash_images.extend(slashpack8)
            if stage == 9:
                player.image_list.extend(player.skinpack9)
                slash_images.extend(slashpack9)
                
                
    for boss in pygame.sprite.groupcollide(bosses, slashes, False,False).keys(): 
       
        
        boss.health -= ((player.selected_closeweapon*0.005/5) + (slash_type+1)*0.001*(LVL+1)/(LVL+1)*5)/2
        #boss.health -= 99999999999999999999
        
            
        

       
      
        if boss.health < 0:
            
            
            
            boss.kill()
            if index == 19:
                final_boss_killed = True
            
            
            for enemy in enemies:
                enemy.kill()
                
            for i in range(random.randint(5,20)):
                food = Food(boss.rect.centerx + random.randint(-20,20),boss.rect.centery + random.randint(-20,20))
                foods.add(food)
            for i in range(random.randint(5,20)):
                pet = Pet(boss.rect.centerx + random.randint(-20,20),boss.rect.centery + random.randint(-20,20))
                pets.add(pet)
            boss_here = False
            score += 10000
            LVL += 1
            limit -= 10000
            
            
                
            
            #rewards
            if stage ==1:
                player.image_list.extend(player.skinpack1)
                player.attack_list.append(2)
                player.guns.extend(player.gunpack1)
                slash_images.extend(slashpack1)
                
               
            if stage == 2:
                player.image_list.extend(player.skinpack2)
                player.attack_list.append(3)
                player.guns.extend(player.gunpack4)
                slash_images.extend(slashpack2)
               
            if stage == 3:
                player.image_list.extend(player.skinpack3)
                player.guns.extend(player.gunpack2)
                slash_images.extend(slashpack3)
            if stage == 4:
                player.image_list.extend(player.skinpack4)
                player.guns.extend(player.gunpack3)
                slash_images.extend(slashpack4)
            if stage ==  5:
                player.image_list.extend(player.skinpack5)
                player.guns.extend(player.gunpack5)
                slash_images.extend(slashpack5)
            if stage == 6:
                player.image_list.extend(player.skinpack6)
                player.guns.extend(player.gunpack6)
                slash_images.extend(slashpack6)
            if stage == 7:
                player.image_list.extend(player.skinpack7)
                player.guns.extend(player.gunpack7)
                slash_images.extend(slashpack7)
            if stage == 8:
                player.image_list.extend(player.skinpack8)
                slash_images.extend(slashpack8)
            if stage == 9:
                player.image_list.extend(player.skinpack9)
                slash_images.extend(slashpack9)
                
        
            
                
        
            
    
    

 
            
            
        
            
    if limit < 0:
        LVL += 1
        limit = first_limit*LVL*20
    if pygame.sprite.spritecollide(player,projectiles,False):
        
        for projectile in pygame.sprite.spritecollide(player,projectiles,False):
            
            player_health -= projectile.index/10000
            projectile.kill()
    if boss_here == False:
        for projectile in projectiles:
            projectile.kill()
    
    
    
    
    
            
    
    

            
    
    
        
    
    
        
    
    
    
    pygame.mixer.music.load('music/the_dumb_ending_music.wav')
    # Draw everything
    screen.blit(background_img,(background_img_x,0))
    screen.blit(background_img,(background_img_x+background_img.get_width(),0))
    if draw:
        
        player.draw(screen)
        bullets.draw(screen)
        enemies.draw(screen)
        foods.draw(screen)
        bosses.draw(screen)
        projectiles.draw(screen)
        pets.draw(screen)
        pets_hatched.draw(screen)
        slashes.draw(screen)
        materials.draw(screen)
    
    
    background_img_x -= 10
    distance += 5*2
    if background_img_x < -background_img.get_width():
        background_img_x = 0
   
   

    # Draw health bar and score
    font = pygame.font.Font(None, 36)
    health_bar = font.render(f"HEALTH: {int(player_health)}/{int(player_original_health)}", True, RED)
    score_bar = font.render(f"SCORE: {int(score)}", True, BLUE)
    weapon_bar = font.render(f"WEAPON: {weapon_ID}", True, BLUE)
    bullet_bar = font.render(f'BULLET_TYPE : {bullet_type + 1}',True,BLUE)
    distance_bar = font.render(f'DISTANCE:{distance}',True,pygame.Color('aquamarine4'
    ))
    killcount_bar = font.render(f'KILLS:{kills}',True,pygame.Color('goldenrod2'))
    
    for boss in bosses:
        
        boss_bar = font.render(f'BOSS_HEALTH{round(boss.health,3)},',True,pygame.Color('orange'))
    stage_bar = font.render(f'STAGE {stage}',True,pygame.Color('darkolivegreen3'))
    
    LVL_bar = font.render(f'level {LVL}',True,RED)
    true_ending_death_message = font.render(' YOU GOT THE: TRUE ENDING',True,RED)
    thank_message = font.render('THIS GAME IS MADE BY SILAS CHAN. THANKS FOR PLAYING!',True,BLUE)
    MAIN_DEV_MESSAGE = font.render('MAIN DEVELOPER (THE GUY CODING THE ENTIRE THING): SILAS CHAN',True,pygame.Color('aqua'))
    MAIN_ARTIST_MESSAGE = font.render('MAIN ARTIST: SILAS CHAN',True,pygame.Color('cornflowerblue'))
    GAME_CRITIC_MESSAGE = font.render('GAME CRITIC AND PARTIAL IDEA MAKER: KARSTON CHAN',True,pygame.Color('lawngreen'))
    GAME_TESTER_MESSAGE = font.render('GAME TESTERS: IAN LAM, MAX LAM, YAN HAU, THEO TURNER,',True,pygame.Color('darkmagenta'))
    ADDITIONAL_GAME_TESTER_MESSAGE = font.render('MOSS CHAN, JONATHAN WINDLE',True,pygame.Color('darkmagenta'))
    MUSIC_MAKER_MESSAGE = font.render('MUSIC ARTIST: SYASHIKUNDA',True,pygame.Color('crimson'))
    
    skin_message = font.render(f'character {player.selected_skin}.{player.tint}.{round(player.light_shade,3)}.{round(player.saturation,3)}',True,pygame.Color('cadetblue1'))
    attack_bar = font.render(f'ATTACK TYPE:{player.selected_attack}',True,pygame.Color('cyan'))
    weapon_class_bar = font.render(f'ITEM:{player.weapon_class}',True,pygame.Color('green'))
    knife_bar = font.render(f'MELEE_WEAPON:{player.selected_closeweapon}',True,pygame.Color('darkslategrey'))
    slash_bar = font.render(f'slash_type:{slash_type}',True,pygame.Color('lightslateblue'))
    slash_size_bar = font.render(f'slash_size:{slash_size}',True,pygame.Color('indigo'))
    slash_speed_bar = font.render(f'slash_speed:{slash_speed}',True,pygame.Color('dodgerblue4'))
    position_bar = font.render(f'x:{player.rect.centerx},y:{player.rect.centery}',True,pygame.Color('darkcyan'))
    petnum_bar = font.render(f'number_of_pets:{len(pets_hatched)}',True,pygame.Color('darkred'))
    material_bar = font.render(f'materials_in_inventory:{len(player.materials_list)}',True,pygame.Color('darkturquoise'))
    inventory_slot_bar = font.render(f'',True,pygame.Color('azure'))
    craft_bar = font.render(f'',True,pygame.Color('darkblue'))
    
    if len(player.materials_images_list) > 0 and len(player.materials_list) > 0 and player.weapon_class == player.weapon_classes[2]:
    
        inventory_slot_bar = font.render(f'item:{player.materials_list[player.selected_material_slot] }',True,pygame.Color('azure'))
        craft_bar = font.render(f'you are able to craft:{player.materials_list[player.selected_material_slot] } guns({len(player.guns)}) and knives({len(player.close_range_weapons)}) [r]',True,pygame.Color('darkblue'))
    
    

    screen.blit(health_bar, (20, 20))
    screen.blit(score_bar, (20, 40))
    screen.blit(weapon_bar, (20, 60))
    screen.blit(bullet_bar,(20,80))
    screen.blit(distance_bar,(20,100))
    screen.blit(killcount_bar,(20,120))
    screen.blit(skin_message,(20,180))
    screen.blit(attack_bar,(20,200))
    screen.blit(weapon_class_bar,(20,220))
    screen.blit(knife_bar,(20,240))
    screen.blit(slash_bar,(20,260))
    screen.blit(slash_size_bar,(20,280))
    screen.blit(slash_speed_bar,(20,300))
    screen.blit(position_bar,(20,320))
    screen.blit(petnum_bar,(20,340))
    
    screen.blit(material_bar,(20,360))
    
    screen.blit(inventory_slot_bar,(20,380))
    screen.blit(craft_bar,(20,420))
    game_over_triggered = False
    

    

    if boss_here == True:
        screen.blit(boss_bar,(SCREEN_WIDTH//2,20))
    else:
        pass
    screen.blit(stage_bar,(20,140))
    screen.blit(LVL_bar,(20,160))

                    
            
            
          
    def game_over(waiting_text):
      
        global running,background_img_x,waiting
        global running,draw,enemies,bosses,projectiles,bullets,foods
        draw = False
        player.kill()
        enemies.empty()
        bosses.empty()
        foods.empty()
        projectiles.empty()
        bullets.empty()
        pets.empty()
        slashes.empty()
        materials.empty()
        
        
        
        message = font.render(waiting_text,True,pygame.Color('orange'))
        message_rect = message.get_rect(center=(SCREEN_WIDTH//2,SCREEN_HEIGHT//3))
        screen.blit(message,message_rect)
        waiting = True
        screen.blit(true_ending_death_message,(SCREEN_WIDTH/2-100,SCREEN_HEIGHT/2))
        screen.blit(thank_message,(0,SCREEN_HEIGHT-100))
        screen.blit(MAIN_DEV_MESSAGE,(20,418))
        screen.blit(MAIN_ARTIST_MESSAGE,(20,438))
        screen.blit(GAME_CRITIC_MESSAGE,(20,458))
        screen.blit(GAME_TESTER_MESSAGE,(20,478))
        screen.blit(ADDITIONAL_GAME_TESTER_MESSAGE,(20,498))
        
        screen.blit(MUSIC_MAKER_MESSAGE,(20,518))
        
        waiting = True
        
        pygame.mixer.music.load('music/the_dumb_ending_music.wav')
        pygame.mixer.music.play(1)
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    waiting = False
          
                
                background_img_x = 0
            
              
                player.speed = 0
          
            pygame.display.update()
    def good_ending():
      
        global running,background_img_x,waiting
        global running,draw,enemies,bosses,projectiles,bullets,foods
        draw = False
        player.kill()
        enemies.empty()
        bosses.empty()
        foods.empty()
        projectiles.empty()
        bullets.empty()
        pets.empty()
        pets_hatched.empty()
        slashes.empty()
        materials.empty()
        
        
        
    
        waiting = True
     
        waiting = True
        
        pygame.mixer.music.load('music/good_ending_ost.mp3')
        pygame.mixer.music.play(1)
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    waiting = False
          
                
                background_img_x = 0
            

                player.speed = 0
            screen.blit(mission_complete_ending_cutscene[0],(0,SCREEN_HEIGHT//2-400))
            pygame.display.update()

                    
    
    if player_health <= 0:
        draw = False
        pygame.display.update()
        player.kill()
        
 
        game_over('YOU DIED!')
    if final_boss_killed:
        good_ending()
        print('good ending')
        pygame.display.update()
        player.kill()
            
       
        
        
        
        
        
        
       

    # Update display
    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()

