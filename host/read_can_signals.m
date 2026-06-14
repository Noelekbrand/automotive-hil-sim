function signals = read_can_signals()
% Läser senaste CAN meddelandet från MathWorks Virtual kanal 2
% och returnerar avkodade signalvärden som en struct.
%
% Output:
%   signals.motor_speed  - motorhastighet (0 eller 200)
%   signals.motor_dir    - motorriktning (0 eller 1)
%   signals.position     - fönsterposition (0 till 100)
%   signals.current      - strömförbrukning (0.20 eller 0.60)

% Standardvärden om ingen data finns tillgänglig
signals.motor_speed = 0;
signals.motor_dir   = 0;
signals.position    = 100;
signals.current     = 0.2;

try
    dbcFile = canDatabase(fullfile(fileparts(mfilename('fullpath')), ...
        '..', 'docs', 'window_lift.dbc'));

    rxCh = canChannel('MathWorks', 'Virtual 1', 2);
    rxCh.Database = dbcFile;
    start(rxCh);
    pause(0.5);

    if rxCh.MessagesAvailable > 0
        msgs = receive(rxCh, rxCh.MessagesAvailable, ...
            'OutputFormat', 'timetable');
        stop(rxCh);

        % Hitta senaste ECU_Status meddelandet
        for i = height(msgs):-1:1
            if msgs.ID(i) == 256
                sig = msgs.Signals{i};
                signals.motor_speed = sig.motor_speed;
                signals.motor_dir   = sig.motor_dir;
                signals.position    = sig.position;
                signals.current     = sig.current;
                break;
            end
        end
    else
        stop(rxCh);
    end

catch e
    warning('read_can_signals: %s', e.message);
end
end