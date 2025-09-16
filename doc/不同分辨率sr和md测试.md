sr      3080Ti  
			1440*1088   ->    1920*1440       
							GPU latency  26.00863ms       38.45FPS
							Host latency 34.12883ms       29.30FPS
			1920*1088    ->   2560*1440
							GPU latency   35.0328ms       28.54FPS
							Host latency 45.5777625ms     21.94FPS
od	    3080Ti  
			1920*1920
							GPU latency   29.03964ms      34.43FPS
							Host latency 41.96911ms       23.83FPS
					
			2560*2560
							GPU latency   48.547817ms     20.60FPS
							Host latency 71.304867ms      14.02FPS
			2560*1440
							GPU latency   28.93977ms      34.56FPS
							Host latency 41.98138ms       23.82FPS
			1920*1088
							GPU latency   17.3521ms      57.62FPS
						 	Host latency 224.4237ms      40.95FPS
					


sr     3090
			1440*1088   ->    1920*1440
							GPU latency    25.5066ms       39.21FPS
							Host latency  29.5605ms        33.83FPS
		    1920*1088    ->   2560*1440
							GPU latency    34.4375ms       29.04FPS
							Host latency  39.7365ms        25.17FPS
od	 	3090  
		    1920*1920
							GPU latency   27.1822ms        36.80FPS
							Host latency 33.7790ms         29.58FPS
		    2560*2560
							GPU latency   46.3114ms        21.60FPS
							Host latency 57.6811ms         17.34FPS



sr 		4090
			1920*1088 ->  2560*1440
							GPU latency: 18.8287 ms        53.11FPS
							Host latency: 24.3653 ms       41.04FPS
			1920*1088 ->  3840*2160
							GPU latency: 44.7618 ms        22.34FPS
							Host latency: 54.5522 ms       18.33FPS
od 		4090
			3840*2176
							GPU latency: 34.2569 ms        29.19FPS
							Host latency: 49.1983 ms	   20.32FPS
			2560*1440	
							GPU latency: 14.6528 ms        68.24FPS
							Host latency: 21.2506 ms	   47.05FPS
			1920*1088
							GPU latency: 7.57054 ms        132.10FPS
							Host latency: 11.3545 ms 	   88.07FPS


ot      3090
			osnet_x0_25_msmt17          GPU latency: 2.12258 ms - Host latency: 4.20971 ms
			osnet_ain_x1_0_imagenet		GPU latency: 9.67209 ms - Host latency: 11.7488 ms
			osnet_x0_5_imagenet     	GPU latency: 3.32288 ms - Host latency: 5.39749 ms
			osnet_x0_75_imagenet		GPU latency: 4.84024 ms - Host latency: 6.91546 ms