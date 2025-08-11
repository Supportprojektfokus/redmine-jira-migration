from enum import IntEnum
import numpy as np
from matplotlib import pyplot as plt

N_PIXEL_ROWS = 4738
N_PIXEL_COLUMNS = 4738
SEGMENT_WIDTH = 45.011  # mm
SEGMENT_GAP_WIDTH = 2.4  # mm
GAP_RADIUS = SEGMENT_GAP_WIDTH / 2
SENSITIVE_RADIUS = SEGMENT_WIDTH + GAP_RADIUS


class CameraSegment(IntEnum):
    A = 1
    B = 2
    C = 3
    D = 4


ROTATION = {
    CameraSegment.A: 270,
    CameraSegment.B: 180,
    CameraSegment.C: 90,
    CameraSegment.D: 0,
}
POSITION = {
    CameraSegment.A: (-1, +1),
    CameraSegment.B: (-1, -1),
    CameraSegment.C: (+1, -1),
    CameraSegment.D: (+1, +1),
}
ZERO_COLOR = {
    CameraSegment.A: "red",
    CameraSegment.B: "orange",
    CameraSegment.C: "brown",
    CameraSegment.D: "pink"
}


def transform_from_sensor_rowcol_to_mosaic_xy(array_2d, segment: CameraSegment):
    """
    Transform a 2D array from the sensor row readout ordering into the mosaic
    XY coordinates with which the sensor images can be stitched together.
    """
    flipped = np.fliplr(array_2d)
    k = ROTATION[segment] // 90
    rotated = np.rot90(flipped, k=k)
    return rotated


def transform_from_mosaic_xy_to_sensor_rowcol(array_2d, segment: CameraSegment):
    """
    Transform a 2D array from the mosaic XY coordinates into sensor row
    readout ordering.
    """
    k = -ROTATION[segment] // 90
    rotated = np.rot90(array_2d, k=k)
    flipped = np.fliplr(rotated)
    return flipped


def get_extent(segment: CameraSegment):
    """Obtain the mosaic XY coordinates which define the borders of a segment."""
    base = np.array([GAP_RADIUS, SENSITIVE_RADIUS])
    x = POSITION[segment][0]
    y = POSITION[segment][1]
    left, right = x * base[::x]
    bottom, top = y * base[::y]
    extent = (left, right, bottom, top)
    return extent


def convert_from_pixel_id_to_mosaic_xy(pixel_id: int, segment: CameraSegment):
    """
    Convert a pixel ID (relating to the sensor row readout order) of a camera
    segment into its associated mosaic XY coordinate.
    """
    pixel_edges = np.linspace(0, SEGMENT_WIDTH, N_PIXEL_COLUMNS+1)
    pixel_width = pixel_edges[1]
    pixel_radius = pixel_width / 2

    centres = GAP_RADIUS + pixel_edges[:-1] + pixel_radius
    X, Y = np.meshgrid(centres, centres)

    column = pixel_id % N_PIXEL_COLUMNS
    row = pixel_id // N_PIXEL_COLUMNS

    x_initial = X[row, column]
    y_initial = Y[row, column]

    x_offset = x_initial * pixel_radius - SENSITIVE_RADIUS
    y_offset = y_initial * pixel_radius + GAP_RADIUS

    theta = np.radians(ROTATION[segment])
    x_rotated = x_offset * np.cos(theta) - y_offset * np.sin(theta)
    y_rotated = x_offset * np.sin(theta) + y_offset * np.cos(theta)

    x_mirrored = -x_rotated
    y_mirrored = y_rotated

    return x_mirrored, y_mirrored


def plot_segment(image_2d, segment: CameraSegment, ax):
    # Transform the 2d image into the appropriate segment orientation
    image_2d_xy = transform_from_sensor_rowcol_to_mosaic_xy(image_2d, segment)

    # Get the border coordinates for the segment image
    extent = get_extent(segment)

    # Plot the image
    imshow = ax.imshow(image_2d_xy, origin="lower", extent=extent)

    # Place a marker at pixel 0
    zero = convert_from_pixel_id_to_mosaic_xy(0, segment)
    ax.plot(*zero, 'o', color=ZERO_COLOR[segment])

    # Annotate the segment with its name
    text_xy = SENSITIVE_RADIUS * np.array(POSITION[segment]) / 2
    ax.text(*text_xy, segment.name, va="center", ha="center", fontsize=30)

    return imshow


def main():
    # Create 2D array of the pixel ids (relating to the sensor row readout order)
    row = np.arange(0, N_PIXEL_ROWS)
    column = np.arange(0, N_PIXEL_COLUMNS)
    C, R = np.meshgrid(column, row)
    pixel_id = (R * N_PIXEL_COLUMNS + C)

    # Create the figure
    fig, ax = plt.subplots()

    # Plot the pixel id image, transforming to the correct pixel
    # positions for each segment
    imshow = plot_segment(pixel_id, segment=CameraSegment.A, ax=ax)
    plot_segment(pixel_id, segment=CameraSegment.B, ax=ax)
    plot_segment(pixel_id, segment=CameraSegment.C, ax=ax)
    plot_segment(pixel_id, segment=CameraSegment.D, ax=ax)

    # Include the axis marker (photons are out of the page)
    ax.arrow(0, 0, 10, 0, width=1, color='cyan', zorder=-1)
    ax.arrow(0, 0, 0, 10, width=1, color='red', zorder=-1)
    ax.text(17, 0, "x", va="center", ha="center", color='cyan', weight='bold')
    ax.text(0, 17, "y", va="center", ha="center", color='red', weight='bold')
    ax.scatter(0, 0, s=80, facecolors='white', edgecolors='black')
    ax.scatter(0, 0, marker='o', color='black', s=0.5)

    # Format axis
    ax.set_xlim(-50, 50)
    ax.set_ylim(-50, 50)
    ax.set_xlabel("X Position (mm)")
    ax.set_ylabel("Y Position (mm)")
    fig.colorbar(imshow, label="Pixel ID")

    plt.show()


if __name__ == '__main__':
    main()
