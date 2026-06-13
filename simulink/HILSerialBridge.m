classdef HILSerialBridge < matlab.System

    properties (Access = private)
        SerialPort
        LastPosition = 100
        LastCurrent = 0.2
    end

    properties (Nontunable)
        ComPort = 'COM7'
        BaudRate = 9600
    end

    methods (Access = protected)
        
        function [out1, out2] = getOutputSizeImpl(~)
            out1 = [1 1];
            out2 = [1 1];
        end

        function [dt1, dt2] = getOutputDataTypeImpl(~)
            dt1 = 'double';
            dt2 = 'double';
        end

        function [c1, c2] = isOutputComplexImpl(~)
            c1 = false;
            c2 = false;
        end

        function [fz1, fz2] = isOutputFixedSizeImpl(~)
            fz1 = true;
            fz2 = true;
        end
        
        function setupImpl(obj)
            if coder.target('MATLAB')
                obj.SerialPort = serial(obj.ComPort, 'BaudRate', obj.BaudRate);
                obj.SerialPort.Terminator = 'LF';
                obj.SerialPort.Timeout = 0.1;
                fopen(obj.SerialPort);
                pause(2);
            end
        end

        function [position, current] = stepImpl(obj, motor_speed, motor_dir, test_obstacle)
            if coder.target('MATLAB')
                if motor_speed > 0 && motor_dir == 1
                    fwrite(obj.SerialPort, 'U', 'char');
                elseif motor_speed > 0 && motor_dir == 0
                    fwrite(obj.SerialPort, 'D', 'char');
                else
                    fwrite(obj.SerialPort, 'S', 'char');
                end

                while obj.SerialPort.BytesAvailable > 0
                    line = fgetl(obj.SerialPort);
                    parts = strsplit(line, ',');
                    if numel(parts) == 2
                        pos_part = strsplit(parts{1}, ':');
                        cur_part = strsplit(parts{2}, ':');
                        obj.LastPosition = str2double(pos_part{2});
                        obj.LastCurrent = str2double(cur_part{2}) / 100;
                    end
                end
            end

            position = obj.LastPosition;

            if test_obstacle >= 0.5
                current = 0.8;
            else
                current = obj.LastCurrent;
            end
        end

        function releaseImpl(obj)
            if coder.target('MATLAB')
                fclose(obj.SerialPort);
                delete(obj.SerialPort);
            end
        end

        function num = getNumInputsImpl(~)
            num = 3;
        end

        function num = getNumOutputsImpl(~)
            num = 2;
        end

        function sts = getSampleTimeImpl(obj)
            sts = createSampleTime(obj, 'Type', 'Inherited');
        end
        
        function flag = isInputDirectFeedthroughImpl(~, ~, ~, ~)
            flag = false;
        end

    end
end