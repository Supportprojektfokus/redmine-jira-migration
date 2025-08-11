from uc_device.logger import get_logger, setup_logger
from uc_control.rpc.client.client import CameraClient
from uc_control.config import GSSConfig
from uc_device.segment import CameraSegment
from uc_device.configuration import Configuration
from time import sleep
import pandas as pd
import numpy as np
from tqdm import trange
from matplotlib import pyplot as plt
from IPython import embed

BROADCAST = CameraSegment.BROADCAST
PATH = "data.csv"


def measure():
    config = GSSConfig.from_file()

    with CameraClient(
            address=config.grpc_server_address,
            client_name="example.py",
            client_description="Client used in the uc_control/example.py"
    ) as client:
        config = Configuration(exposure=30)
        client.write_camera_configuration(segment=BROADCAST, configuration=config)
        client.go_to_standby(segment=BROADCAST)
        client.go_to_imaging(segment=BROADCAST)

        d_list = []
        n_seconds = 2000
        for _ in trange(n_seconds):
            telemetry = client.read_telemetry(segment=BROADCAST)
            for segment, item in telemetry.items():
                d_list.append(dict(
                    segment=segment.name,
                    index=item.current_image_index,
                    abstime=item.abstime,
                    current_image_first_row_abstime=item.current_image_first_row_abstime,
                    current_image_last_row_abstime=item.current_image_last_row_abstime,
                    next_image_first_row_abstime=item.next_image_first_row_abstime,
                    next_image_last_row_abstime=item.next_image_last_row_abstime,
                ))
            sleep(1)

        df = pd.DataFrame(d_list)
        df.to_csv(PATH)

        client.go_to_standby(segment=BROADCAST)
        client.go_to_setup(segment=BROADCAST)


def analyse():
    df = pd.read_csv(PATH)
    df = df.iloc[1:]

    fig_diff, ax_diff = plt.subplots()

    grouped = df.groupby(["index", "segment"]).mean().reset_index()
    for segment in ["A", "B", "C", "D"]:
        grouped_segment = grouped.loc[grouped["segment"] == segment]
        index = grouped_segment["index"].values
        current_image_first_row_abstime = grouped_segment["current_image_first_row_abstime"].values
        diff_s = np.diff(current_image_first_row_abstime, prepend=np.nan) * 1e-3

        ax_diff.plot(index, diff_s, label=segment)

    ax_diff.set_xlabel("Image Index")
    ax_diff.set_ylabel("t_first(i+1) - t_first(i)")
    ax_diff.legend(title="Segment")
    plt.show()


if __name__ == '__main__':
    # Setup the logger so the log messages are visible
    setup_logger("uc_device")
    setup_logger("uc_control")

    measure()
    analyse()
