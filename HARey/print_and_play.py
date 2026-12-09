"""This module contains the class PrintAndPlay, whicard_h automates the creation of cards."""

import os
from fpdf import FPDF

# Function to plot a card set
def print_card_set(self, *flags, id = 'Gem', save_folder=None, BEST_AR=True, bleed = 0.1):
    """
    Print a set of memory cards for one constellation.

    This includes:
        - A first cardback with colors cardback_1, accent_1
        - A second cardback with colors cardback_2, accent_2
        - The constellation without CON_LINES and names
        - The constellation with CON_LINES, ecliptic and north indicator
    
    Arguments:
    id (str) : constellation id (e.g 'Ori' for Orion)
    save_folder (str) : folder in whicard_h the cards are saved. If None, the cards are saved in the current directory
    bleed (float) : size of the bleed around the card images in incard_hes. This is used to ensure that the card image completely overlaps the cardback when printed.

    Flags:
    BEST_AR : if True, the constellation is rotated to the best aspect ratio to completely fill the card. Otherwise, the constellation is plotted north up.
    """
    # Directory in whicard_h the cards are saved
    dir = save_folder if not save_folder == None else '.'

    #Check if the directory already exists, if not make it
    if not os.path.exists(dir):
        os.mkdir(dir)

    self.FLAGS = self.flags.resolve(*flags)  # Update flags according to the call overrides
    self.COLORS = self.colors.colors


    # Create the two cardbacks
    self.plot_cardback(id = id, *flags, main_color = self.COLORS['cardback_1'], accent_color = self.COLORS['accent_1'],save_name=f'{dir}/{id}_back_1.png')
    self.plot_cardback(id = id, *flags, main_color =self.COLORS['cardback_2'], accent_color = self.COLORS['accent_2'], save_name=f'{dir}/{id}_back_2.png')

    # Plot the constellations, one with CON_LINES and one without
    flags = (*flags, '-con_lines', '-show')
    self.plot_card(id = id, *flags, BEST_AR=BEST_AR, save_name=f'{dir}/{id}_bare_3.png')
    flags = (*flags, 'con_lines', '-show')
    self.plot_card(id = id, *flags, BEST_AR=BEST_AR, save_name=f'{dir}/{id}_lines_4.png')

    print(f"Created card set for {id}")


# Function to arrange card images in a PDF ready to print    
def print_and_play(self, folder = './', filename = 'constellations_cards.pdf', mode='one_sided', grid=(2,2), bleed=0.1,  n_copies=1, orientation='P', CARDBACKS = True, CUTTING_HELPERS = True, ADD_BLEED = False):
    """
    Create a PDF with all the images in the folder, arranging them in a 2 sided print ready for cutting. The cards are grouped in groups of 1, 2 or 4.
    In the case of 2 or 4, fronts and backs are printed on opposite sides.

    Arguments:
        - folder (str) : folder in whicard_h the pdf is saved. If None, the pdf is saved in the current directory  
        - filename (str) : name of the pdf file. If None, the pdf is saved as 'constellations_cards.pdf'
        - mode ('one_sided', 'two_sided', 'foldable') : print mode, either one sided, two sided, or reflected (two-sided by folding the page). 
        - BACK_PRESENTS (bool) : True if cardbacks are present, False either.
        - CUTTING_HEPLERS (bool) : If True, adds cutting helpers to the pdf.
        - bleed (float) : size of the bleed around the card in incard_hes. The bleed is cut away from the card and is added only to ensure that cutting does not leave a white edge on the card.

    """ 

    if not mode in ('one_sided', 'two_sided', 'foldable'):
        raise(ValueError("Mode not recognized. The supported modes are one_sided, two_sided and foldable"))

    if not orientation in ('P', 'L'):
        raise(ValueError("Orienation must be either 'P' for portrais or 'L' for landscape"))
    
    if mode == 'foldable' and grid[1] != 2:
        raise(ValueError("In foldable mode, the grid must be (..., 2)"))

    # How many cards are to be grouped together
    group_by = 1 if mode == 'one_sided' else 2 if not CARDBACKS else 4

    # Get all the images in the folder
    files = os.listdir(folder)
    cards = [file for file in files if file.endswith('.png')]

    # Sort the cards alphabetically. The cards are saved as {id}_back_1.png, {id}_back_2.png, {id}_bare_3.png, {id}_lines_4.png when they are created with print_card_set.
    # In this way each group of 4 or 2 cards is made by subsequent cards when ordered 
    cards.sort() 
    cards = cards*n_copies

    # Create the pdf file
    pdf = FPDF(orientation=orientation, unit="in", format="A4")

    # Compute the cards width and height without and with the bleed
    card_w, card_h = self.width, self.height    
    card_wb, card_hb = card_w + 2*bleed, card_h + 2*bleed  

    grid_1 = pdf.w//card_wb, pdf.h//card_hb
    grid_2 = pdf.h//card_wb, pdf.w//card_hb

    current_is_best = grid_1[0]*grid_1[1]>= grid_2[0]*grid_2[1]
    best_grid = grid_1 if current_is_best else grid_2

    print(f'The card size is {card_w} x {card_h} in, with also the bleed {card_wb} x {card_hb} \n'
          f'The best arrangement is a {best_grid[0]} x {best_grid[1]} grid, with {'current' if current_is_best else 'inverted'} orientation.\n'
          f'The remaining space is {pdf.w - grid[0]*card_wb:.2f} horizontally and {pdf.h - grid[1]*card_hb:.2f} vertically.')
    

    grid_w, grid_h = grid    
    cards_per_page = grid_w*grid_h       

    # Compute the distance from the page margin
    margin_w = (pdf.w - grid_w*card_wb)/2
    margin_h = (pdf.h - grid_h*card_hb)/2

    n_cards = len(cards)

    # Get the number of pages required with the count function (n-1)//k + 1. 
    # If the cards are both fronts and backs, count how many pages are needed for the fronts alone and double it 
    n_pages = ((n_cards-1)//(2*cards_per_page) + 1)*2 if mode=='two_sided' else (n_cards-1)//cards_per_page + 1

    # Create all the pages and print the separating lines
    for _ in range(n_pages):
        pdf.add_page()
        for j in range(1, grid_h):
            pdf.line(0, margin_h + j*card_hb, pdf.w,  margin_h + j*card_hb)
        for i in range(1, grid_w):    
            pdf.line(margin_w + i*card_wb, 0, margin_w + i*card_wb, pdf.h)  


    # Plot the cards. The position of a card is determined from its index and if it's front or back
    # The cards are ordered alphabetically as back_1, back_2, front_1, front_2, ecc...

    for n, card in enumerate(cards):        
        half_gb = group_by//2           # Half the group size 
        group_index = n//group_by       # Index of the group
        index_in_group = n%group_by     # Index of the card inside of the group
        is_back = False

        if mode == 'one_sided':
            x = n % grid_w
            y = (n%cards_per_page) // grid_w
            page = n//cards_per_page + 1

        elif mode == 'foldable':
            is_back = index_in_group < half_gb
            n_type = half_gb*group_index + index_in_group%half_gb
            x = n_type % grid_w
            y = is_back
            page = (2*n_type)//cards_per_page + 1

        else:
            is_back = index_in_group < half_gb
            n_type = half_gb*group_index + index_in_group%half_gb
            x = grid_w - n_type%grid_w - 1 if is_back else n_type%grid_w
            y = (n_type%cards_per_page)//grid_w
            page = 2*(n_type//cards_per_page) + 1 + is_back                
        
        pdf.page = page
        # Print the cards touching at the bleeds

        if ADD_BLEED:
            image_x = margin_w + x*card_wb + bleed
            image_y = margin_h + y*card_hb + bleed
            image_w = card_w
            image_h = card_h
        else :
            image_x = margin_w + x*card_wb
            image_y = margin_h + y*card_hb
            image_w = card_wb
            image_h = card_hb

        if mode=='foldable' and is_back:
            with pdf.rotation(180, image_x + image_w/2, image_y + image_h/2):
                pdf.image(f'{folder}/{card}', image_x , image_y, image_w, image_h)
        else :
            pdf.image(f'{folder}/{card}', image_x, image_y, image_w, image_h)
        

    # Print the cutting helper lines, only on front pages in two_sided mode
    if CUTTING_HELPERS:
        helpers_every = 2 if mode == 'two_sided' else 1
        for page in range(1, n_pages+1, helpers_every):
            pdf.page = page       
            pdf.set_draw_color(50)

            for j in range(grid_h):
                # Left margin lines
                pdf.line(0, margin_h + j*card_hb + bleed, 0.5*margin_w, margin_h + j*card_hb + bleed)
                pdf.line(0, margin_h + j*card_hb + bleed + card_h, 0.5*margin_w, margin_h + j*card_hb + bleed + card_h)

                # Right margin lines
                pdf.line(pdf.w, margin_h + j*card_hb + bleed, pdf.w - 0.5*margin_w, margin_h + j*card_hb + bleed)
                pdf.line(pdf.w, margin_h + j*card_hb + bleed + card_h, pdf.w - 0.5*margin_w, margin_h + j*card_hb + bleed + card_h)

            for i in range(grid_w):
                # Top margin lines
                pdf.line(margin_w + i*card_wb + bleed, 0 , margin_w + i*card_wb + bleed, 0.5*margin_h)
                pdf.line(margin_w + i*card_wb + bleed + card_w, 0 , margin_w + i*card_wb + bleed + card_w, 0.5*margin_h)

                # Bottom margin lines
                pdf.line(margin_w + i*card_wb + bleed, pdf.h , margin_w + i*card_wb + bleed, pdf.h - 0.5*margin_h)
                pdf.line(margin_w + i*card_wb + bleed + card_w, pdf.h , margin_w + i*card_wb + bleed + card_w, pdf.h - 0.5*margin_h)

            # Internal helpers
            for i in range(grid_w+1):
                for j in range(grid_h):
                    pdf.line(margin_w + i*card_wb - 0.5*bleed, margin_h + j*card_hb + bleed, margin_w + i*card_wb + 0.5*bleed, margin_h + j*card_hb + bleed)
                    pdf.line(margin_w + i*card_wb - 0.5*bleed, margin_h + j*card_hb + bleed + card_h, margin_w + i*card_wb + 0.5*bleed, margin_h + j*card_hb + bleed + card_h)

            for i in range(grid_w):
                for j in range(grid_h+1):
                    pdf.line(margin_w + i*card_wb + bleed, margin_h + j*card_hb - 0.5*bleed, margin_w + i*card_wb + bleed, margin_h + j*card_hb + 0.5*bleed)
                    pdf.line(margin_w + i*card_wb + bleed + card_w, margin_h + j*card_hb - 0.5*bleed, margin_w + i*card_wb + bleed + card_w, margin_h + j*card_hb + 0.5*bleed)
                

    pdf.page = n_pages
    print(f'\n{n_cards} cards have been printed in the file {filename}\n')
    pdf.output(f'{folder}/{filename}')

